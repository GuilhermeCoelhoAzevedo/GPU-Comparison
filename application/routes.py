from application import app, client
from flask import Flask, render_template, request, session, url_for, redirect, flash, json, jsonify
from application.models import Gpu
from application.forms import gpuForm

import google.oauth2.id_token
from google.auth.transport import requests

firebase_request_adapter = requests.Request()

@app.route("/")
@app.route("/index", methods=['GET', 'POST'])
def index():
    #AJAX FOR GPU FILTERS
    if request.method == 'POST':
        if request.is_json:
            filters = request.get_json(force=True)

            with client.context():
                gpu_list = []
                gpu = Gpu.query().order()

                if filters["geometryShader"]:
                    gpu = gpu.filter(Gpu.geometryShader==filters["geometryShader"])

                if filters["tessellationShader"]:
                    gpu = gpu.filter(Gpu.tessellationShader==filters["tessellationShader"])

                if filters["shaderInt16"]:
                    gpu = gpu.filter(Gpu.shaderInt16==filters["shaderInt16"])

                if filters["sparseBinding"]:
                    gpu = gpu.filter(Gpu.sparseBinding==filters["sparseBinding"])

                if filters["textureCompressionETC2"]:
                    gpu = gpu.filter(Gpu.textureCompressionETC2==filters["textureCompressionETC2"])

                if filters["vertexPipelineStoresAndAtomics"]:
                    gpu = gpu.filter(Gpu.vertexPipelineStoresAndAtomics==filters["vertexPipelineStoresAndAtomics"])


                for u in gpu:
                    gpu_list.append(u.key.id())
                    
                results = json.dumps(gpu_list)

                return results

    with client.context():
        gpu = Gpu.query().order()
        return render_template('index.html', index=True, gpuData=gpu)

@app.route("/login", methods=['GET', 'POST'])
def login():
    id_token = request.cookies.get("token")
    error_message = None
    claims = None

    if id_token:
        try:
            claims = google.oauth2.id_token.verify_firebase_token(id_token, firebase_request_adapter)
            
            #CONTROL USER SESSION
            session['name']     = claims['name']
            session['email']    = claims['email']

            flash(f"{claims['email']}, you are successfully logged in!", "success")

            return redirect(url_for("index"))

        except ValueError as exc:
            error_message = str(exc)
            flash("Sorry, something went wrong!", "danger")

    return render_template('login.html', login=True)

@app.route("/logout")
def logout():
    session.pop('name', None)
    session.pop('email', None)

    return redirect(url_for('login'))

@app.route("/gpu", methods=['GET', 'POST'])
def gpu():
    #CHECK IF USER IS LOGGED IN
    if not session.get('email'):
        return redirect(url_for("index"))
    
    form = gpuForm()

    #INSERT GPU IN THE DATABASE
    with client.context():
        if form.validate_on_submit():
            id                              = form.id.data.upper().strip()
            manufacturer                    = form.manufacturer.data.upper().strip()
            date_issued                     = form.date_issued.data
            geometryShader                  = form.geometryShader.data
            tessellationShader              = form.tessellationShader.data
            shaderInt16                     = form.shaderInt16.data
            sparseBinding                   = form.sparseBinding.data
            textureCompressionETC2          = form.textureCompressionETC2.data
            vertexPipelineStoresAndAtomics  = form.vertexPipelineStoresAndAtomics.data

            gpu = Gpu(id=id, 
                    manufacturer=manufacturer,
                    date_issued=date_issued,
                    geometryShader=geometryShader,
                    tessellationShader=tessellationShader,
                    shaderInt16=shaderInt16,
                    sparseBinding=sparseBinding,
                    textureCompressionETC2=textureCompressionETC2,
                    vertexPipelineStoresAndAtomics=vertexPipelineStoresAndAtomics
                    )
                    
            gpu.put()

            flash(f"{id}, was successfully included!", "success")
            
            return redirect(url_for('index'))

    return render_template('gpu.html', form=form)

@app.route("/editGPU/<id>", methods=['GET', 'POST'])
def editGPU(id):
    with client.context():   
        gpuData = Gpu.get_by_id(id)

        #CHECK IF THERE IS A GPU WITH THIS URL
        if not gpuData:
            return redirect(url_for('index'))

        form    = gpuForm()
        
        if request.method == 'GET':
            form.id.data                                = gpuData.key.id()
            form.id_hidden.data                         = gpuData.key.id()
            form.manufacturer.data                      = gpuData.manufacturer
            form.date_issued.data                       = gpuData.date_issued
            form.geometryShader.data                    = gpuData.geometryShader
            form.tessellationShader.data                = gpuData.tessellationShader
            form.shaderInt16.data                       = gpuData.shaderInt16
            form.sparseBinding.data                     = gpuData.sparseBinding
            form.textureCompressionETC2.data            = gpuData.textureCompressionETC2
            form.vertexPipelineStoresAndAtomics.data    = gpuData.vertexPipelineStoresAndAtomics

        #UPDATE GPU DATA
        if form.validate_on_submit():
            gpuData.key.delete()

            id                              = form.id.data.upper().strip()
            manufacturer                    = form.manufacturer.data.upper().strip()
            date_issued                     = form.date_issued.data
            geometryShader                  = form.geometryShader.data
            tessellationShader              = form.tessellationShader.data
            shaderInt16                     = form.shaderInt16.data
            sparseBinding                   = form.sparseBinding.data
            textureCompressionETC2          = form.textureCompressionETC2.data
            vertexPipelineStoresAndAtomics  = form.vertexPipelineStoresAndAtomics.data

            gpu = Gpu(id=id, 
                manufacturer=manufacturer,
                date_issued=date_issued,
                geometryShader=geometryShader,
                tessellationShader=tessellationShader,
                shaderInt16=shaderInt16,
                sparseBinding=sparseBinding,
                textureCompressionETC2=textureCompressionETC2,
                vertexPipelineStoresAndAtomics=vertexPipelineStoresAndAtomics
            )
                    
            gpu.put()

            flash(f"{id}, was successfully updated!", "success")

            return redirect(url_for('index'))

        return render_template('gpu.html', gpuData=gpuData, form=form)

@app.route("/compare", methods=['GET', 'POST'])
def compare():
    #AJAX FOR GPU LIST
    if request.method == 'POST':
        if request.is_json:
            with client.context():
                gpu = Gpu.query().order()
                gpu_list = []

                for u in gpu:
                    gpu_list.append(u.key.id())
                    
                results = json.dumps(gpu_list)

                return results

    return render_template('compare.html', compare=True)

@app.route("/results/<id>")
def results(id):
    vsPosition = id.find('vs')

    if not vsPosition:
        return redirect(url_for('index'))
        
    key1 = id[0:vsPosition]
    key2 = id[vsPosition+2:]
    
    with client.context(): 
        gpu1 = Gpu.get_by_id(key1)
        gpu2 = Gpu.get_by_id(key2)

        if not gpu1 or not gpu2:
            return redirect(url_for('index'))

        return render_template('results.html', gpu1=gpu1, gpu2=gpu2)

@app.route("/details/<id>")
def details(id):
    with client.context():   
        gpuData = Gpu.get_by_id(id)

        #CHECK IF THERE IS A GPU WITH THIS URL
        if not gpuData:
            return redirect(url_for('index'))

        return render_template('details.html', gpuData=gpuData)