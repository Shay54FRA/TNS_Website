from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectMultipleField, SubmitField, SelectField, DateField, widgets
from wtforms.validators import DataRequired, Length, ValidationError
from datetime import date

# Ce widget permet d'afficher des cases à cocher au lieu d'une liste déroulante classique
class MultiCheckboxField(SelectMultipleField):
    widget = widgets.ListWidget(prefix_label=False)
    option_widget = widgets.CheckboxInput()

class NouveauProjetForm(FlaskForm):
    # 1. Titre du projet
    titre = StringField('Titre du Projet', validators=[
        DataRequired(message="Le titre est obligatoire"),
        Length(min=3, max=80, message="Le titre doit faire entre 3 et 80 caractères")
    ])

    # 2. Description
    description = TextAreaField('Description détaillée', validators=[
        DataRequired(),
        Length(min=3, message="La description doit être plus longue")
    ])

    # 3. Commanditaire
    commanditaire = SelectField("Commanditaire / Client", choices=[], validators=[DataRequired()])

    # 4. Chef de Projet
    chefDeProjet = SelectField("Chef de Projet", choices=[], validators=[DataRequired()])

    # 5. Domaines
    domaines = MultiCheckboxField('Domaines concernés', choices=[
        ('dev_web', 'Développement Web'),
        ('cyber', 'Cybersécurité'),
        ('ia', 'Intelligence Artificielle'),
        ('data', 'Data Science'),
        ('infra', 'Infrastructure & Cloud'),
        ('mobile', 'Développement Mobile'),
    ])

    # 6. Intervenants
    intervenants = MultiCheckboxField('Intervenants assignés', choices=[])

    # 7. Date de fin
    echeance = DateField("Echeance prévue", format='%Y-%m-%d', validators=[DataRequired()])
    
    def validate_date_jalon(self, field):
        if field.data < date.today():
            raise ValidationError("L'échéance ne peut pas être dans le passé")

    submit = SubmitField('Créer le projet')

class JalonForm(FlaskForm):
    titre = StringField('Titre du jalon', validators=[DataRequired()])
    descript = TextAreaField('Description')
    echeance = DateField('Échéance', validators=[DataRequired()])
    submit = SubmitField('Enregistrer le jalon')