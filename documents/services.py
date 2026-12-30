import hashlib
import mimetypes
import os

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import Document, DocumentApproval, DocumentRevision


def validate_uploaded_file(uploaded_file):
    ext = os.path.splitext(uploaded_file.name)[1].lower()
    if ext not in settings.ALLOWED_DOCUMENT_EXTENSIONS:
        allowed = ', '.join(sorted(settings.ALLOWED_DOCUMENT_EXTENSIONS))
        raise ValidationError(f'File type "{ext}" is not allowed. Permitted: {allowed}')
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if uploaded_file.size > max_bytes:
        raise ValidationError(f'File exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE_MB} MB.')


def extract_file_metadata(uploaded_file):
    sha256 = hashlib.sha256()
    for chunk in uploaded_file.chunks():
        sha256.update(chunk)
    uploaded_file.seek(0)
    mime_type, _ = mimetypes.guess_type(uploaded_file.name)
    return {
        'file_name': os.path.basename(uploaded_file.name),
        'file_size': uploaded_file.size,
        'mime_type': mime_type or 'application/octet-stream',
        'checksum_sha256': sha256.hexdigest(),
    }


@transaction.atomic
def submit_revision_for_approval(revision, approvers):
    revision.approval_status = DocumentRevision.ApprovalStatus.PENDING_APPROVAL
    revision.save(update_fields=['approval_status', 'updated_at'])
    revision.document.status = Document.Status.IN_REVIEW
    revision.document.save(update_fields=['status', 'updated_at'])

    created = []
    for approver in approvers:
        approval, _ = DocumentApproval.objects.get_or_create(
            revision=revision,
            approver=approver,
            defaults={'decision': DocumentApproval.Decision.PENDING},
        )
        created.append(approval)
    return created


@transaction.atomic
def decide_revision_approval(approval, decision, comments=''):
    if decision not in (DocumentApproval.Decision.APPROVED, DocumentApproval.Decision.REJECTED):
        raise ValidationError('Decision must be APPROVED or REJECTED.')
    approval.decision = decision
    approval.comments = comments
    approval.decided_at = timezone.now()
    approval.save(update_fields=['decision', 'comments', 'decided_at', 'updated_at'])

    revision = approval.revision
    all_approvals = list(revision.approvals.all())
    if any(a.decision == DocumentApproval.Decision.REJECTED for a in all_approvals):
        revision.approval_status = DocumentRevision.ApprovalStatus.REJECTED
        revision.save(update_fields=['approval_status', 'updated_at'])
    elif all(a.decision == DocumentApproval.Decision.APPROVED for a in all_approvals):
        DocumentRevision.objects.filter(document=revision.document, is_current=True).update(is_current=False)
        revision.approval_status = DocumentRevision.ApprovalStatus.APPROVED
        revision.is_current = True
        revision.save(update_fields=['approval_status', 'is_current', 'updated_at'])
        doc = revision.document
        doc.current_version = revision.revision_number
        doc.status = Document.Status.APPROVED
        doc.save(update_fields=['current_version', 'status', 'updated_at'])
    return approval
