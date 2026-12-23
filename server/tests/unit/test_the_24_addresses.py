# The contract of Send's server: the 24 addresses moved from the-cyber-boardroom/SGraph-AI__App__Send dev 522192c
# (Issues__Send #287), with their methods, and nothing else. A vault address here, or a Send address missing, fails.
from unittest                                                                    import TestCase
from sgraph_ai_app_send.lambda__user.fast_api.Fast_API__SGraph__App__Send__User import Fast_API__SGraph__App__Send__User

THE_24 = sorted([
    'GET /api/info/health', 'GET /api/info/server', 'GET /api/info/status', 'GET /api/info/version', 'GET /api/info/versions',
    'POST /api/transfers/create', 'POST /api/transfers/upload/{transfer_id}', 'POST /api/transfers/complete/{transfer_id}',
    'GET /api/transfers/info/{transfer_id}', 'GET /api/transfers/download/{transfer_id}', 'GET /api/transfers/download-base64/{transfer_id}',
    'DELETE /api/transfers/delete/{transfer_id}', 'GET /api/transfers/check-token/{token_name}', 'POST /api/transfers/validate-token/{token_name}',
    'GET /api/presigned/capabilities', 'POST /api/presigned/initiate', 'POST /api/presigned/complete',
    'POST /api/presigned/cancel/{transfer_id}/{upload_id}', 'GET /api/presigned/upload-url/{transfer_id}', 'GET /api/presigned/download-url/{transfer_id}',
    'POST /api/early-access/signup',
    'GET /api/public-preview/og/{public_id}', 'GET /api/public-preview/og-image/{public_id}', 'GET /api/public-preview/info/{public_id}'])

class test_the_24_addresses(TestCase):

    def test__exactly_the_24(self):
        app   = Fast_API__SGraph__App__Send__User().setup().app()
        paths = app.openapi()['paths']
        have  = sorted(f'{method.upper()} {path}' for path, ops in paths.items() for method in ops)
        assert len(THE_24) == 24
        assert have == THE_24
        assert not any('/api/vault' in p for p in paths)
