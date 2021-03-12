from google.cloud import ndb

class Gpu(ndb.Model):
    manufracturer                   = ndb.StringProperty()
    date_issued                     = ndb.DateProperty()
    geometryShader                  = ndb.BooleanProperty()
    tessellationShader              = ndb.BooleanProperty()
    shaderInt16                     = ndb.BooleanProperty()
    sparseBinding                   = ndb.BooleanProperty()
    textureCompressionETC2          = ndb.BooleanProperty()
    vertexPipelineStoresAndAtomics  = ndb.BooleanProperty()