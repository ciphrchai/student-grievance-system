document.addEventListener("DOMContentLoaded", function () {
  // Update login label when role dropdown changes
  const roleSelect = document.getElementById("roleSelect");
  const idLabel = document.getElementById("identifierLabel");
  const idInput = document.getElementById("identifierInput");

  function syncLoginLabels() {
    if (!roleSelect || !idLabel || !idInput) return;
    if (roleSelect.value === "Student") {
      idLabel.textContent = "Email or USN";
      idInput.placeholder = "Enter email or USN";
    } else {
      idLabel.textContent = "Email or Employee Code";
      idInput.placeholder = "Enter email or employee code";
    }
  }
  if (roleSelect) {
    roleSelect.addEventListener("change", syncLoginLabels);
    syncLoginLabels();
  }

  // Student Feedback modal
  const feedbackModal = document.getElementById("feedbackModal");
  if (feedbackModal) {
    feedbackModal.addEventListener("show.bs.modal", function (event) {
      const btn = event.relatedTarget;
      if (!btn) return;
      document.getElementById("feedbackForm").action = `/student/complaints/${btn.dataset.ticketId}/feedback`;
      document.getElementById("fbTicketLabel").textContent = `#${btn.dataset.ticketId} - ${btn.dataset.ticketTitle}`;
      document.getElementById("fbResolutionSummary").textContent = btn.dataset.resolutionNotes || "-";
    });
  }

  // Staff Resolution modal
  const resolveModal = document.getElementById("resolveModal");
  if (resolveModal) {
    resolveModal.addEventListener("show.bs.modal", function (event) {
      const btn = event.relatedTarget;
      if (!btn) return;
      document.getElementById("resolveForm").action = `/staff/complaints/${btn.dataset.ticketId}/resolve`;
      document.getElementById("resTicketLabel").textContent = `#${btn.dataset.ticketId} - ${btn.dataset.ticketTitle}`;
      document.getElementById("resStudentLabel").textContent = btn.dataset.studentInfo || "";
    });
  }

  // Admin Staff Assignment modal
  const assignModal = document.getElementById("assignModal");
  if (assignModal) {
    assignModal.addEventListener("show.bs.modal", function (event) {
      const btn = event.relatedTarget;
      if (!btn) return;
      document.getElementById("assignForm").action = `/admin/complaints/${btn.dataset.ticketId}/assign`;
      document.getElementById("assignTicketLabel").textContent = `#${btn.dataset.ticketId} - ${btn.dataset.ticketTitle}`;
      const sel = document.getElementById("assignStaffSelect");
      if (sel) sel.value = btn.dataset.staffId || "";
    });
  }

  // Edit Category modal
  const editCatModal = document.getElementById("editCategoryModal");
  if (editCatModal) {
    editCatModal.addEventListener("show.bs.modal", function (event) {
      const btn = event.relatedTarget;
      if (!btn) return;
      document.getElementById("editCategoryForm").action = `/admin/categories/${btn.dataset.id}/edit`;
      document.getElementById("editCatName").value = btn.dataset.name;
      document.getElementById("editCatDesc").value = btn.dataset.desc || "";
      document.getElementById("editCatPriority").value = btn.dataset.priority;
      document.getElementById("editCatSla").value = btn.dataset.sla;
    });
  }

  // Edit Department modal
  const editDeptModal = document.getElementById("editDepartmentModal");
  if (editDeptModal) {
    editDeptModal.addEventListener("show.bs.modal", function (event) {
      const btn = event.relatedTarget;
      if (!btn) return;
      document.getElementById("editDepartmentForm").action = `/admin/departments/${btn.dataset.id}/edit`;
      document.getElementById("editDeptName").value = btn.dataset.name;
      document.getElementById("editDeptHod").value = btn.dataset.hod;
      document.getElementById("editDeptBlock").value = btn.dataset.block;
    });
  }

  // Complaint Details modal
  const detailModal = document.getElementById("detailModal");
  if (detailModal) {
    detailModal.addEventListener("show.bs.modal", function (event) {
      const btn = event.relatedTarget;
      if (!btn) return;
      document.getElementById("detTitle").textContent = `#${btn.dataset.id} - ${btn.dataset.title}`;
      document.getElementById("detMeta").textContent = btn.dataset.meta || "";
      document.getElementById("detDesc").textContent = btn.dataset.desc || "";
      document.getElementById("detAssigned").textContent = btn.dataset.assigned || "Unassigned";
      document.getElementById("detRemarks").textContent = btn.dataset.remarks || "-";
      document.getElementById("detResolution").textContent = btn.dataset.resolution || "Not resolved yet";
      document.getElementById("detFeedback").textContent = btn.dataset.feedback || "No feedback yet";
    });
  }
});
