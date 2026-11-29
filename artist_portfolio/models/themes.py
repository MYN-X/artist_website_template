from ..extensions import db

class Theme(db.Model):
    __tablename__ = "themes"

    id = db.Column(db.Integer, primary_key=True)
    dark_mode = db.Column(db.Boolean, nullable=True)
    light_mode = db.Column(db.Boolean, nullable=True)
    neutral_mode = db.Column(db.Boolean, nullable=True)
    ui_id = db.Column(
        db.Integer,
        db.ForeignKey("ui.id"),
        nullable=False,
        index=True,
    )

    # relationship
    ui = db.relationship("Ui", back_populates="themes")
