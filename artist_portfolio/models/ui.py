from ..extensions import db

class Ui(db.Model):
    __tablename__ = "ui"

    id = db.Column(db.Integer, primary_key=True)
    default_ui = db.Column(db.Boolean, nullable=True)
    modernist_ui = db.Column(db.Boolean, nullable=True)
    fullscreen_ui = db.Column(db.Boolean, nullable=True)

    # relationship 
    themes = db.relationship(
        "Theme",
        back_populates="ui",
        cascade="all, delete-orphan",
        order_by="Theme.id",
        lazy=True
    )


def get_ui_appearance():

    from .themes import Theme

    ui = Ui.query.first()
    theme = Theme.query.filter_by(ui_id=ui.id).first() if ui else None

    if not theme:
        theme = Theme.query.first()

    modernist = bool(ui and ui.modernist_ui)
    default = bool(ui and ui.default_ui)
    fullscreen = bool(ui and ui.fullscreen_ui)

    if not modernist and not fullscreen and not default:
        default = True

    if theme and theme.dark_mode:
        theme_name = "dark-mode"
    elif theme and theme.light_mode:
        theme_name = "light-mode"
    else:
        theme_name = "neutral-mode"

    return {
        "modernist_ui": modernist,
        "default_ui": default,
        "fullscreen_ui":fullscreen,
        "theme": theme_name,
    }