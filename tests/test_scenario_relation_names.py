import unittest

from proteus import Model
from trytond.modules import get_modules
from trytond.tests.test_tryton import drop_db
from trytond.tests.tools import activate_modules, set_user


@unittest.skipUnless('audit_trail' in get_modules(), 'Requires audit_trail')
class TestRelationNames(unittest.TestCase):

    def setUp(self):
        drop_db()
        super().setUp()

    def tearDown(self):
        drop_db()
        super().tearDown()

    def test(self):
        config = activate_modules(['nantic_common', 'audit_trail'])
        Configuration = Model.get('audit_trail.log.configuration', config=config)
        IrModel = Model.get('ir.model', config=config)
        User = Model.get('res.user', config=config)
        user_model, = IrModel.find([('name', '=', 'res.user')])
        configuration = Configuration(1)
        configuration.models.new(model=user_model, operation='read', number=0)
        configuration.models.new(model=user_model, operation='write', number=2)
        configuration.save()
        configuration.reload()
        self.assertEqual(user_model.rec_name, user_model.string)
        self.assertCountEqual([line.rec_name for line in configuration.models], [
            f'{user_model.string} — Read — 0',
            f'{user_model.string} — Write — 2',
            ])

        reader = User(name='Audit Reader', login='audit-reader')
        reader.save()
        access = config.get_proxy('ir.model.field.access')
        access.create([{
                    'model': 'audit_trail.log.configuration.model',
                    'field': 'number', 'perm_read': False,
                    }], config.context)
        set_user(reader, config=config)
        configuration.reload()
        self.assertCountEqual([line.rec_name for line in configuration.models], [
            f'{user_model.string} — Read',
            f'{user_model.string} — Write',
            ])
