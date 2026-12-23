# send.sgit.ai (v0.1.26 and later) checks an access key by calling POST /api/transfers/complete/access-key-check:
# 401 means "wrong key", 404 means "this key works". It does so because check-token would put the key in the address.
# That rests on the order inside complete: the key is checked first, then the transfer is looked up, and a use is
# counted only for a real transfer. Keep that order until a real key check exists that takes the key in a header and
# counts nothing (Issues__Send #287); then the site moves to it and this test can go with it.
from unittest                                                                    import TestCase
from osbot_utils.utils.Env                                                       import set_env
from sgraph_ai_app_send.lambda__user.fast_api.Fast_API__SGraph__App__Send__User import Fast_API__SGraph__App__Send__User
from sgraph_ai_app_send.lambda__user.user__config                                import ENV_VAR__SGRAPH_SEND__ACCESS_TOKEN, HEADER__SGRAPH_SEND__ACCESS_TOKEN
from sgraph_ai_app_send.lambda__user.service.Admin__Service__Client             import Admin__Service__Client

KEY  = 'made-up-key-for-the-order-test'
PATH = '/api/transfers/complete/access-key-check'

class Counting_Admin_Client(Admin__Service__Client):                             # an admin client that knows one key and counts its uses; no network
    uses : int = 0
    def token_lookup(self, name):
        known = name == KEY
        return type('R', (), dict(status_code = 200 if known else 404, json = lambda _: dict(status='active') if known else {}))()
    def token_use(self, **kwargs):
        self.uses += 1

class test_Routes__Transfers__key_check_order(TestCase):

    def test__env_key__wrong_is_401__right_is_404(self):                          # no admin service: the key from the environment
        set_env(ENV_VAR__SGRAPH_SEND__ACCESS_TOKEN, KEY)
        try:
            client = Fast_API__SGraph__App__Send__User().setup().client()
            assert client.post(PATH, headers={HEADER__SGRAPH_SEND__ACCESS_TOKEN: 'wrong'}).status_code == 401
            assert client.post(PATH, headers={}                                    ).status_code == 401
            assert client.post(PATH, headers={HEADER__SGRAPH_SEND__ACCESS_TOKEN: KEY    }).status_code == 404
        finally:
            set_env(ENV_VAR__SGRAPH_SEND__ACCESS_TOKEN, '')

    def test__admin_key__wrong_is_401__right_is_404__and_nothing_is_counted(self):
        admin  = Counting_Admin_Client()
        client = Fast_API__SGraph__App__Send__User(admin_service_client=admin).setup().client()
        assert client.post(PATH, headers={HEADER__SGRAPH_SEND__ACCESS_TOKEN: 'wrong'}).status_code == 401
        assert client.post(PATH, headers={HEADER__SGRAPH_SEND__ACCESS_TOKEN: KEY    }).status_code == 404
        assert admin.uses == 0                                                     # the check costs the key nothing
