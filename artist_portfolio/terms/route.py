from flask import render_template, Blueprint
import logging
from ..models import User, Client, get_ui_appearance

logging.basicConfig(level=logging.DEBUG)

terms = Blueprint(
    "terms",
    __name__,
    template_folder="./../templates",
    static_folder="./../templates/terms",
    static_url_path="/terms/static"
)

@terms.route('/terms')
def terms_route():
    ga_id = Client.query.filter_by(name='oom_dass').first()
    ga_id = ga_id.ga4_measurement_id if ga_id else None
    # Refactor: Filter by the current tenant (artist_id)
    user = User.query.first()
    
    name = user.name.upper()
    appearance = get_ui_appearance()
    default_ui = appearance["default_ui"]
    modernist_ui = appearance["modernist_ui"]
    theme = appearance["theme"]

    
    return render_template('terms.html', 
                           name=name, 
                           ga_id=ga_id, 
                           default_ui=default_ui,
                            modernist_ui=modernist_ui,
                             theme=theme )
