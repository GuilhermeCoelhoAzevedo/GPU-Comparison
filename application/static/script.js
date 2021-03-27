/***********************************************************************************/
/********************************General functions**********************************/
/***********************************************************************************/
setTimeout(function() {
    $('#flashMessage').fadeOut('fast');
}, 2000); 

/***********************************************************************************/
/********************************Firebase functions*********************************/
/***********************************************************************************/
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
        alert('Unable to log in: ' + error);
    }
);

/***********************************************************************************/
/********************************Index.html functions*******************************/
/***********************************************************************************/
window.addEventListener("pageshow", () => {
    if(document.getElementById('gpu-filters')){
        filter_gpu();
    }
});

function get_filters() {
    //CHECK FILTERS OF INDEX.HTML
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
            //CREATING NEW TABLE WITH THE DATA RETRIEVE
            var gpu_table = "";
            var tblBody = document.createElement("tbody");
            tblBody.setAttribute("id", "gpu_tbody");
            $.each(result, function(i, item) {
                //CREATING ROWS WITH THE SEARCH RESULTS
                var gpu_url = '/details/' + item;

                var createLink = document.createElement("a");
                var createLinkText = document.createTextNode(item);
                createLink.setAttribute('href', gpu_url);
                createLink.appendChild(createLinkText);

                var row = document.createElement("tr");
                var cell = document.createElement("td");
                cell.setAttribute('colspan', '2');

                //CREATING EDIT BUTTON
                gpu_edit = "/editGPU/" + item;
                var createLinkEdit = document.createElement("a");
                var createLinkTextEdit = document.createTextNode("Edit");
                createLinkEdit.setAttribute('class', 'btn btn-primary');
                createLinkEdit.setAttribute('href', gpu_edit);
                createLinkEdit.appendChild(createLinkTextEdit);

                var cellEdit = document.createElement("td");
                cellEdit.setAttribute('class', 'btn-edit');

                cell.appendChild(createLink);
                
                if(document.cookie != "token="){
                    cellEdit.appendChild(createLinkEdit);
                }

                row.appendChild(cell);
                row.appendChild(cellEdit);
                tblBody.appendChild(row);
            });
    
            document.getElementById('gpu_tbody').replaceWith(tblBody);

        },
        error: function (event, jqxhr, settings, thrownError) {
            alert('Error to filter data. Please try again!');
        }
    });
}

/***********************************************************************************/
/********************************Compare.html functions*****************************/
/***********************************************************************************/
var gpuData;

function search_gpu(idSearch, idUL){
    if (!gpuData){
        //GETTING GPU DATA
        $.ajax({
            url: '/compare',
            type: 'POST',
            dataType: 'json',
            contentType: 'application/json',
            success: function (result, status, request) {
                gpuData = result;
            },
            error: function (event, jqxhr, settings, thrownError) {
                alert('Error to filter data. Please try again!');
            }
        });
    }
    var createLu = document.createElement("ul");
    createLu.setAttribute("id", idUL);

    var currentValue = document.getElementById(idSearch).value.toUpperCase();

    //CREATE SEARCH RESULTS LIST
    if(currentValue) {
        $.each(gpuData, function(i, item) {
            const regex =  new RegExp(currentValue,'g');
            if (item.match(regex)){
                var createLi = document.createElement("li");
                var createLink = document.createElement("a");
                var createLinkText = document.createTextNode(item);
                createLink.setAttribute('onclick', "search_click('" + idSearch + "', '" + item + "', '" + idUL + "')");
                createLink.appendChild(createLinkText);
                createLi.appendChild(createLink);
                createLu.appendChild(createLi);
            }
        });
    };
    document.getElementById(idUL).replaceWith(createLu);
}

function search_click(idSearch, gpu, idUL){
    var createLu = document.createElement("ul");    
    
    createLu.setAttribute("id", idUL);   
    document.getElementById(idUL).replaceWith(createLu);

    if(gpu){
        document.getElementById(idSearch).value = gpu;
    }
}

if(document.getElementById('compare-gpu')) {
    document.getElementById('compare-gpu').onclick = function() {
        var value1 = document.getElementById('searchInput').value
        var value2 = document.getElementById('searchInput2').value
        
        //CHECK IF FIRST GPU IS VALID
        if (Object.values(gpuData).indexOf(value1) == -1) {
            alert("Select a valid GPU!");
            document.getElementById('searchInput').focus();
            return false;
        }

        //CHECK IF SECOND GPU IS VALID
        if (Object.values(gpuData).indexOf(value2) == -1) {
            alert("Select a valid GPU!");
            document.getElementById('searchInput2').focus();
            return false;
        }

        document.getElementById('compare-gpu').setAttribute("href", "/results/" + value1 + 'vs' + value2)
    };
};
