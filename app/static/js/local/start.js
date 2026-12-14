// Every HTML page should have a complimentary JS file, 
// even if it's empty
$('#editDeadline').on('show.bs.modal', function (event) {
  var button = $(event.relatedTarget) // Button that triggered the modal
  var id = button.data('id')
  var description = button.data('description')
  // Update the modal's content
  var modal = $(this)
  modal.find('#deadlineid').val(id)
  modal.find('#deadlineDescription').val(description) 
});

$('#editDeadline').on('shown.bs.modal', function() {
    var textarea = $(this).find('.deadlineEditTextarea')[0];

    if (textarea) {
        autoResize(textarea);
    }
});

$('#deleteDeadline').on('show.bs.modal', function (event) {
  var button = $(event.relatedTarget) // Button that triggered the modal
  var id = button.data('id') // Extract info from data-id
  var modal = $(this)
  modal.find('#deadlineid').val(id)
});

function autoResize(textarea) {
    var maxHeight = 300;
    textarea.style.height = 'auto';
    var scrollHeight = textarea.scrollHeight;
    textarea.style.height = Math.min(scrollHeight, maxHeight) + 'px';
    textarea.style.overflowY = scrollHeight > maxHeight ? 'auto' : 'hidden';
}

$('#exampleTextarea, .deadlineEditTextarea').on('input', function() {
    autoResize(this);
});