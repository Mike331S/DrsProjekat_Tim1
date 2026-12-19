from datetime import date

import click
from flask.cli import with_appcontext
from werkzeug.security import generate_password_hash

from .extensions import db
from .models import ROLES, User


@click.command("demo-users")
@click.password_option(prompt="Lozinka za nove demo naloge", confirmation_prompt=True)
@with_appcontext
def demo_users(password):
    """Create missing local accounts without modifying existing users."""
    if not password.strip() or not 8 <= len(password) <= 128:
        raise click.ClickException("Unesi od 8 do 128 znakova.")
    for role, name in zip(ROLES, ("Žarko", "Đorđe", "Čedomir")):
        email = f"{role}@example.com"
        if db.session.scalar(db.select(User.id).filter_by(email=email)):
            click.echo(f"Preskočen postojeći nalog {email}")
            continue
        db.session.add(User(
            first_name=name, last_name="Šarić", email=email, role=role,
            birth_date=date(1998, 5, 19), gender="male", country="Srbija",
            street="Jovana Cvijića", house_number="12a",
            password_hash=generate_password_hash(password, method="scrypt"),
        ))
        click.echo(f"{role} — {email}")
    db.session.commit()


@click.command("set-role")
@click.argument("email")
@click.argument("role", type=click.Choice(ROLES))
@with_appcontext
def set_role(email, role):
    """Change a role from a local terminal only."""
    user = db.session.scalar(db.select(User).filter_by(email=email.strip().lower()))
    if not user:
        raise click.ClickException("Korisnik nije pronađen.")
    user.role = role
    db.session.commit()
    click.echo(f"{email} — {role}")
