// site.js - small helpers

document.addEventListener('DOMContentLoaded', function(){
  // file input image preview (works on add_item page)
  const fileInput = document.querySelector('input[type="file"]');
  if(fileInput){
    fileInput.addEventListener('change', function(e){
      const file = e.target.files[0];
      if(!file) return;
      const preview = document.getElementById('imagePreview');
      if(preview){
        const reader = new FileReader();
        reader.onload = function(ev){ preview.src = ev.target.result; preview.style.display = 'block'; }
        reader.readAsDataURL(file);
      }
    });
  }

  // simple client-side validation for contact field (if exists)
  const form = document.querySelector('form[data-validate="true"]');
  if(form){
    form.addEventListener('submit', function(ev){
      const contact = form.querySelector('input[name="contact"]');
      if(contact && contact.value.length > 0){
        const val = contact.value.trim();
        if(val.length < 4){
          ev.preventDefault();
          alert('Please provide a valid contact (email or phone).');
          contact.focus();
        }
      }
    });
  }
});
