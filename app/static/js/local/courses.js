/* global Dropzone */
Dropzone.autoDiscover = false;

$(function() {
    $(".syllabus-upload").each(function() {
        var container = $(this).parent();
        var submit = container.find(".syllabus-submit");
        var message = container.find(".syllabus-upload-message");
        var uploader = new Dropzone(this, {
            autoProcessQueue: false,
            maxFiles: 1,
            maxFilesize: 24, // MB
            acceptedFiles: ".doc,.docx,.pdf,.txt,.zip",
            clickable: this.querySelector(".dz-message"),
            addRemoveLinks: true,
            dictRemoveFile: "Remove selection",
            accept: function(file, done) {
                done();
                submit.prop("disabled", false);
                message.text("File selected. Click Submit syllabus to upload.");
            }
        });

        uploader.on("removedfile", function() {
            if (!uploader.getQueuedFiles().length) {
                submit.prop("disabled", true);
                message.empty();
            }
        });
        uploader.on("processing", function(file) {
            submit.prop("disabled", true);
            file.previewElement.querySelector(".dz-remove").remove();
            message.text("Submitting syllabus…");
        });
        uploader.on("error", function(file, error, xhr) {
            uploader.removeFile(file);
            message.text(!xhr ? error : xhr.status === 409
                ? "This course already has a syllabus. Refresh the page."
                : "Upload failed. Select the file again to retry.");
        });
        uploader.on("success", function() {
            uploader.disable();
            message.text("Syllabus submitted. Refresh the page to view the updated course.");
        });
        $(this).on("submit", function(event) {
            event.preventDefault();
        });
        submit.on("click", function() {
            uploader.processQueue();
        });
    });
});

function delete_syllabus(form_id) {
    swal({
        title: "Are you sure?",
        text: "You will not be able to recover this file!",
        type: "warning",
        showCancelButton: true,
        confirmButtonColor: "#DD6B55",
        confirmButtonText: "Yes, delete it!",
        closeOnConfirm: false
    }, function() {
         $(form_id).submit();
    });
};

function showPrograms(division) {
    var programID = '#programs-'+ division;
    if($(programID).css('display') == 'none'){
        $(programID).css('display', 'block');


    } else {
        $(programID).css('display', 'none');
    }

    $('#icon-'+ division).toggleClass('glyphicon-plus')
    $('#icon-'+ division).toggleClass('glyphicon-minus')
}


function showCourses(program) {
    var programID = '#courses-'+ program;
    if($(programID).css('display') == 'none'){
        $(programID).css('display', 'block');


    } else {
        $(programID).css('display', 'none');
    }

    $('#coursesIcon-'+ program).toggleClass('glyphicon-plus')
    $('#coursesIcon-'+ program).toggleClass('glyphicon-minus')
}
