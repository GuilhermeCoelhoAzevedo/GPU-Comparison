from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, BooleanField
from wtforms_components import DateField
from wtforms.validators import DataRequired, ValidationError, Length

from application import client

class gpuForm(FlaskForm):
    id                              = StringField("Name", validators=[DataRequired(), Length(max=50)])
    id_hidden                       = StringField("Name")
    manufacturer                    = StringField("Manufacturer", validators=[DataRequired(), Length(max=30)])
    date_issued                     = DateField("Date issued", format='%Y-%m-%d')
    geometryShader                  = BooleanField("GeometryShader")
    tessellationShader              = BooleanField("tessellationShader")
    shaderInt16                     = BooleanField("ShaderInt16")
    sparseBinding                   = BooleanField("SparseBinding")
    textureCompressionETC2          = BooleanField("TextureCompressionETC2")
    vertexPipelineStoresAndAtomics  = BooleanField("VertexPipelineStoresAndAtomics")
    submit                          = SubmitField("Save GPU")


    def validate_id(self, id):
        entity_key  = client.key("Gpu", id.data.upper().strip())
        gpuData     = client.get(entity_key)

        #VALIDATION CHECKING IF THE GPU NAME IS BEING REPEATED
        #VALIDATION CREATED FOR ADD/EDIT GPU
        if gpuData:
            if self.id_hidden.data.upper().strip() == id.data.upper().strip():
                update_error = False
            else:
                update_error = True               
        else:
            update_error = False        

        if update_error:
            raise ValidationError("GPU name already exists in the system!")