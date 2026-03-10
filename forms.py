from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length

class LoginForm(FlaskForm):
    username = StringField('Brukernavn', validators=[DataRequired()])
    password = PasswordField('Passord', validators=[DataRequired()])
    submit = SubmitField('Logg inn')

class SectionForm(FlaskForm):
    title = StringField('Tittel', validators=[DataRequired(), Length(max=150)])
    description = TextAreaField('Beskrivelse')
    submit = SubmitField('Lagre seksjon')