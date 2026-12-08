/* prefix+number and course name are alternatives, not combined. Typing in one side disables the other so the either/or rule is visible. */
(function () {
  var prefixField = document.getElementById('prefix');
  var numberField = document.getElementById('number');
  var nameField   = document.getElementById('name');
  if (!prefixField || !numberField || !nameField) { return; }
  var codeFields = [prefixField, numberField];

  function setDisabled(fields, state) {fields.forEach(function (f) { f.disabled = state; });}
  function sync() {
    var codeUsed = codeFields.some(function (f) { return f.value.trim() !== ''; });
    var nameUsed = nameField.value.trim() !== '';
    setDisabled(codeFields, nameUsed && !codeUsed);
    setDisabled([nameField], codeUsed && !nameUsed);
  }

  codeFields.concat([nameField]).forEach(function (f) {
    f.addEventListener('input', sync);
  });

  sync();
})();