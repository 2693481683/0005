from django import forms
from django.utils.translation import gettext_lazy as _
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Field, Div, Submit, Row, Column
from crispy_forms.bootstrap import AppendedText, PrependedText

from .models import Facility


class FacilityForm(forms.ModelForm):
    class Meta:
        model = Facility
        fields = [
            'name', 'category', 'specification', 'brand', 'model', 'serial_number',
            'purchase_date', 'purchase_price', 'supplier',
            'area', 'location', 'responsible_person',
            'condition', 'usage_status',
            'expected_lifespan_years',
            'description', 'image',
        ]
        widgets = {
            'purchase_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.attrs = {'enctype': 'multipart/form-data'}
        self.helper.layout = Layout(
            Row(
                Column('name', css_class='form-group col-md-6'),
                Column('category', css_class='form-group col-md-6'),
            ),
            Row(
                Column('specification', css_class='form-group col-md-4'),
                Column('brand', css_class='form-group col-md-4'),
                Column('model', css_class='form-group col-md-4'),
            ),
            Row(
                Column('serial_number', css_class='form-group col-md-6'),
                Column('expected_lifespan_years', css_class='form-group col-md-6'),
            ),
            Div(
                html='<h5 class="card-title">采购信息</h5>',
                css_class='card-header',
            ),
            Div(
                Row(
                    Column('purchase_date', css_class='form-group col-md-4'),
                    Column(PrependedText('purchase_price', '¥'), css_class='form-group col-md-4'),
                    Column('supplier', css_class='form-group col-md-4'),
                ),
                css_class='card-body',
            ),
            Div(
                html='<h5 class="card-title">位置信息</h5>',
                css_class='card-header mt-4',
            ),
            Div(
                Row(
                    Column('area', css_class='form-group col-md-4'),
                    Column('location', css_class='form-group col-md-4'),
                    Column('responsible_person', css_class='form-group col-md-4'),
                ),
                css_class='card-body',
            ),
            Div(
                html='<h5 class="card-title">状态信息</h5>',
                css_class='card-header mt-4',
            ),
            Div(
                Row(
                    Column('condition', css_class='form-group col-md-6'),
                    Column('usage_status', css_class='form-group col-md-6'),
                ),
                css_class='card-body',
            ),
            Div(
                html='<h5 class="card-title">其他信息</h5>',
                css_class='card-header mt-4',
            ),
            Div(
                'description',
                'image',
                css_class='card-body',
            ),
            Div(
                Submit('submit', _('保存'), css_class='btn btn-primary'),
                css_class='card-footer text-end',
            ),
        )
        
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
