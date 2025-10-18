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

firebase.auth().setPersistence(firebase.auth.Auth.Persistence.SESSION).then(() => {
    initializeAuth();
});

function initializeAuth(){
    firebase.auth().onAuthStateChanged(function(user) {
        if(user) {
            //CREATE COOKIE WITH THE USER DATA
            user.getIdToken().then(function(token) {
                document.cookie = "token=" + token + ";domain=;path=/";
            });
        } else {
            //CREATE LOGIN CONTAINER
            if(document.getElementById('firebase-auth-container')) {
                var ui = new firebaseui.auth.AuthUI(firebase.auth());
                ui.start('#firebase-auth-container', uiConfig);
            }
            document.cookie = "token=" + ";domain=;path=/";
        }
        }, function(error) {
            alert('Unable to log in: ' + error);
        }
    );
};
/***********************************************************************************/
/********************************Index.html functions*******************************/
/***********************************************************************************/
window.addEventListener("pageshow", () => {
    if(document.getElementById('gpu-filters')){
        filter_gpu();
    }

    if(document.getElementById('compare-gpu')){
        document.getElementById('searchInput').value = ""
        document.getElementById('searchInput2').value = ""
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

                //CREATING EDIT BUTTON
                gpu_edit = "/editGPU/" + item;
                var createLinkEdit = document.createElement("a");
                var createLinkTextEdit = document.createTextNode("Edit");
                createLinkEdit.setAttribute('class', 'btn btn-primary');
                createLinkEdit.setAttribute('href', gpu_edit);
                
                //CREATE ICON OF EDIT BUTTON
                var svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
                svg.setAttributeNS(null, "width", '16');
                svg.setAttributeNS(null, "height", '16');
                svg.setAttributeNS(null, "fill", 'currentColor');
                svg.setAttributeNS(null, "class", 'bi bi-pencil');
                svg.setAttributeNS(null, "viewBox", '0 0 16 16');
    
                let use = document.createElementNS('http://www.w3.org/2000/svg', 'path');
                use.setAttributeNS(null, 'd', 'M12.146.146a.5.5 0 0 1 .708 0l3 3a.5.5 0 0 1 0 .708l-10 10a.5.5 0 0 1-.168.11l-5 2a.5.5 0 0 1-.65-.65l2-5a.5.5 0 0 1 .11-.168l10-10zM11.207 2.5 13.5 4.793 14.793 3.5 12.5 1.207 11.207 2.5zm1.586 3L10.5 3.207 4 9.707V10h.5a.5.5 0 0 1 .5.5v.5h.5a.5.5 0 0 1 .5.5v.5h.293l6.5-6.5zm-9.761 5.175-.106.106-1.528 3.821 3.821-1.528.106-.106A.5.5 0 0 1 5 12.5V12h-.5a.5.5 0 0 1-.5-.5V11h-.5a.5.5 0 0 1-.468-.325z');
                svg.appendChild(use);
                
                //APPEND INFORMATION TO A TAG
                createLinkEdit.appendChild(svg);
                createLinkEdit.appendChild(createLinkTextEdit);

                var cellEdit = document.createElement("td");

                cell.appendChild(createLink);
                
                //CHECK IF USER IS LOGGEDIN
                cellEdit.appendChild(createLinkEdit);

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

function compare_gpu(){
    var value1 = document.getElementById('searchInput').value
    var value2 = document.getElementById('searchInput2').value

    if(!gpuData){
        return false;
    }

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
}

