if(document.getElementById('sign-out')) {
    document.getElementById('sign-out').onclick = function() {
        // ask firebase to sign out the user
        firebase.auth().signOut();
    };
};

var uiConfig = {
    signInSuccessUrl: '/login',
    signInOptions: [
    firebase.auth.GoogleAuthProvider.PROVIDER_ID,
    firebase.auth.EmailAuthProvider.PROVIDER_ID
    ]
};

firebase.auth().onAuthStateChanged(function(user) {
    if(user) {
        //CREATE COOKIE WITH THE USER DATA
        user.getIdToken().then(function(token) {
        document.cookie = "token=" + token;
    });
    } else {
        //CREATE LOGIN CONTAINER
        if(document.getElementById('firebase-auth-container')) {
            var ui = new firebaseui.auth.AuthUI(firebase.auth());
            ui.start('#firebase-auth-container', uiConfig);
        }
        document.cookie = "token=";
    }
    }, function(error) {
        console.log(error);
        alert('Unable to log in: ' + error);
    }
);

if(document.getElementById('edit')) {
    document.getElementById('edit').onclick = function() {
        $("#FormEdit").prop('disabled', false);
    };
};

setTimeout(function() {
    $('#flashMessage').fadeOut('fast');
}, 2000); 

function get_filters() {
    let geometryShader                  = document.getElementById('geometryShader').checked;
    let tessellationShader              = document.getElementById('tessellationShader').checked;
    let shaderInt16                     = document.getElementById('shaderInt16').checked;
    let sparseBinding                   = document.getElementById('sparseBinding').checked;
    let textureCompressionETC2          = document.getElementById('textureCompressionETC2').checked;
    let vertexPipelineStoresAndAtomics  = document.getElementById('vertexPipelineStoresAndAtomics').checked;
    
    var filters = {
        geometryShader: geometryShader,
        tessellationShader: tessellationShader,
        shaderInt16: shaderInt16,
        sparseBinding: sparseBinding,
        textureCompressionETC2: textureCompressionETC2,
        vertexPipelineStoresAndAtomics: vertexPipelineStoresAndAtomics
    };

    return filters;
}

function filter_gpu() {
    let filters = get_filters();
    const post_filters = JSON.stringify(filters);

    $.ajax({
        url: '/index',
        type: 'POST',
        data: post_filters,
        dataType: 'json',
        contentType: 'application/json',
        success: function (result, status, request) {
            console.log('success');

            var gpu_table = "";
            var tblBody = document.createElement("tbody");
            tblBody.setAttribute("id", "gpu_tbody");

            $.each(result, function(i, item) {
                const gpu_url = '/details/' + item.replace(/\s/g, '%20');
        
                var createLink = document.createElement("a");
                var createLinkText = document.createTextNode(item);
                createLink.setAttribute('href', gpu_url);
                createLink.appendChild(createLinkText);

                var row = document.createElement("tr");
                var cell = document.createElement("td");
                
                cell.appendChild(createLink);
                row.appendChild(cell);
                tblBody.appendChild(row);
            });
    
            document.getElementById('gpu_tbody').replaceWith(tblBody);

        },
        error: function (event, jqxhr, settings, thrownError) {
            console.log('event: ' + JSON.stringify(event));
            console.log('jqxhr: ' + jqxhr);
            console.log('settings: ' + settings);
            console.log('thrownError: ' + thrownError);
            alert('Error to filter data. Please try again!');
        }
    });
}