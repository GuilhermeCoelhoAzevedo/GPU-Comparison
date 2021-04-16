from application import app, client
from flask import Flask, render_template, request, session, url_for, redirect, flash, json, jsonify
from application.forms import gpuForm
from datetime import datetime

from google.cloud import datastore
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

            gpu_list    = []
            query       = client.query(kind='Gpu')

            if filters["geometryShader"]:
                query.add_filter("geometryShader", "=", True)

            if filters["tessellationShader"]:
                query.add_filter("tessellationShader", "=", True)

            if filters["shaderInt16"]:
                query.add_filter("shaderInt16", "=", True)

            if filters["sparseBinding"]:
                query.add_filter("sparseBinding", "=", True)

            if filters["textureCompressionETC2"]:
                query.add_filter("textureCompressionETC2", "=", True)

            if filters["vertexPipelineStoresAndAtomics"]:
                query.add_filter("vertexPipelineStoresAndAtomics", "=", True)

            gpu = query.fetch()

            for u in gpu:
                gpu_list.append(u.key.name)
                
            results = json.dumps(gpu_list)

            return results
    
    query   = client.query(kind='Gpu')
    gpu     = query.fetch()
    
    return render_template('index.html', index=True, gpuData=gpu)

@app.route("/login", methods=['GET', 'POST'])
def login():
    id_token = request.cookies.get("token")
    error_message = None
    claims = None
    session.pop('email', None)

    if id_token:
        try:
            claims = google.oauth2.id_token.verify_firebase_token(id_token, firebase_request_adapter)

            session['email']    = claims['email']

            flash(f"{claims['email']}, you are successfully logged in!", "success")

            return redirect(url_for("index"))

        except ValueError as exc:
            error_message = str(exc)
            flash("Sorry, something went wrong!", "danger")

    return render_template('login.html', login=True)

@app.route("/logout")
def logout():
    session.pop('email', None)

    return redirect(url_for('login'))

@app.route("/gpu", methods=['GET', 'POST'])
def gpu():
    #CHECK IF USER IS LOGGED IN
    if not session.get('email'):
        flash("You must be logged in to create a GPU", "danger")
        return redirect(url_for("index"))
    
    form    = gpuForm()
    title   = "New GPU"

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
        
        gpu = datastore.Entity(key = client.key('Gpu', id))
       
        gpu.update({
            'manufacturer' : manufacturer,
            'date_issued' : datetime.combine(date_issued, datetime.min.time()),
            'geometryShader' : geometryShader,
            'tessellationShader' : tessellationShader,
            'shaderInt16' : shaderInt16,
            'sparseBinding' : sparseBinding,
            'textureCompressionETC2' : textureCompressionETC2,
            'vertexPipelineStoresAndAtomics' : vertexPipelineStoresAndAtomics
        })
        
        client.put(gpu)

        flash(f"{id}, was successfully included!", "success")
        
        return redirect(url_for('index'))

    return render_template('gpu.html', form=form, title=title)

@app.route("/editGPU/<id>", methods=['GET', 'POST'])
def editGPU(id):
    #CHECK IF USER IS LOGGED IN
    if not session.get('email'):
        flash("You must be logged in to edit a GPU", "danger")
        return redirect(url_for("index"))

    entity_key  = client.key("Gpu", id)
    gpuData = client.get(entity_key)

    #CHECK IF THERE IS A GPU WITH THIS URL
    if not gpuData:
        return redirect(url_for('index'))

    form    = gpuForm()
    title   = "Edit GPU"

    if request.method == 'GET':
        form.id.data                                = gpuData.key.name
        form.id_hidden.data                         = gpuData.key.name
        form.manufacturer.data                      = gpuData['manufacturer']
        form.date_issued.data                       = gpuData['date_issued']
        form.geometryShader.data                    = gpuData['geometryShader']
        form.tessellationShader.data                = gpuData['tessellationShader']
        form.shaderInt16.data                       = gpuData['shaderInt16']
        form.sparseBinding.data                     = gpuData['sparseBinding']
        form.textureCompressionETC2.data            = gpuData['textureCompressionETC2']
        form.vertexPipelineStoresAndAtomics.data    = gpuData['vertexPipelineStoresAndAtomics']

    #UPDATE GPU DATA
    if form.validate_on_submit():
        entity_key  = client.key("Gpu", id)
        client.delete(entity_key)

        id                              = form.id.data.upper().strip()
        manufacturer                    = form.manufacturer.data.upper().strip()
        date_issued                     = form.date_issued.data
        geometryShader                  = form.geometryShader.data
        tessellationShader              = form.tessellationShader.data
        shaderInt16                     = form.shaderInt16.data
        sparseBinding                   = form.sparseBinding.data
        textureCompressionETC2          = form.textureCompressionETC2.data
        vertexPipelineStoresAndAtomics  = form.vertexPipelineStoresAndAtomics.data
        
        gpu = datastore.Entity(key = client.key('Gpu', id))
       
        gpu.update({
            'manufacturer' : manufacturer,
            'date_issued' : datetime.combine(date_issued, datetime.min.time()),
            'geometryShader' : geometryShader,
            'tessellationShader' : tessellationShader,
            'shaderInt16' : shaderInt16,
            'sparseBinding' : sparseBinding,
            'textureCompressionETC2' : textureCompressionETC2,
            'vertexPipelineStoresAndAtomics' : vertexPipelineStoresAndAtomics
        })
        
        client.put(gpu)

        flash(f"{id}, was successfully updated!", "success")

        return redirect(url_for('index'))

    return render_template('gpu.html', gpuData=gpuData, form=form, title=title)

@app.route("/compare", methods=['GET', 'POST'])
def compare():
    #AJAX FOR GPU LIST
    if request.method == 'POST':
        if request.is_json:
            query       = client.query(kind='Gpu')
            gpu         = query.fetch()
            gpu_list    = []

            for u in gpu:
                gpu_list.append(u.key.name)
                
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

    entity_key  = client.key("Gpu", key1)
    gpu1        = client.get(entity_key)

    entity_key  = client.key("Gpu", key2)
    gpu2        = client.get(entity_key)

    if not gpu1 or not gpu2:
        return redirect(url_for('index'))

    return render_template('results.html', gpu1=gpu1, gpu2=gpu2)

@app.route("/details/<id>")
def details(id):
    entity_key  = client.key("Gpu", id)
    gpuData     = client.get(entity_key)

    #CHECK IF THERE IS A GPU WITH THIS URL
    if not gpuData:
        return redirect(url_for('index'))

    return render_template('details.html', gpuData=gpuData)