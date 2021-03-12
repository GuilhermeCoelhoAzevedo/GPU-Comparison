from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, BooleanField
from wtforms.fields.html5 import DateField
from wtforms.validators import DataRequired

class gpuForm(FlaskForm):
    id                              = StringField("Name", validators=[DataRequired()])
    id_hidden                       = StringField("Name")
    manufracturer                   = StringField("Manufracturer", validators=[DataRequired()])
    date_issued                     = DateField("Date issued", format='%Y-%m-%d')
    geometryShader                  = BooleanField("GeometryShader")
    tessellationShader              = BooleanField("tessellationShader")
    shaderInt16                     = BooleanField("ShaderInt16")
    sparseBinding                   = BooleanField("SparseBinding")
    textureCompressionETC2          = BooleanField("TextureCompressionETC2")
    vertexPipelineStoresAndAtomics  = BooleanField("VertexPipelineStoresAndAtomics")
    submit                          = SubmitField("Save GPU")