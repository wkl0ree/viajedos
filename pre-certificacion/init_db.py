import argparse
from base import create_app
from models import db, User, Trip
from datetime import date, timedelta


def init_db(seed: bool = False):
    app = create_app()
    with app.app_context():
        try:
            db.create_all()
            print('Tablas creadas (si no existían).')

            if seed:
                # Usuario de prueba
                email = 'test@example.com'
                if not User.query.filter_by(email=email).first():
                    user = User(first_name='Usuario', last_name='Prueba', email=email)
                    user.set_password('password123')
                    db.session.add(user)
                    db.session.commit()
                    print(f'Usuario de prueba creado: {email} / password123')
                else:
                    print('Usuario de prueba ya existe.')

                owner = User.query.filter_by(email=email).first()
                if owner:
                    # Viaje de prueba
                    if not Trip.query.filter_by(destination='Playa de prueba').first():
                        trip = Trip(
                            destination='Playa de prueba',
                            description='Un viaje de ejemplo creado por init_db',
                            start_date=date.today(),
                            end_date=date.today() + timedelta(days=3),
                            user_id=owner.user_id,
                        )
                        db.session.add(trip)
                        db.session.commit()
                        print('Viaje de prueba creado.')
                    else:
                        print('Viaje de prueba ya existe.')

        except Exception as e:
            print('Error al inicializar la base de datos:', e)
            raise


def main():
    parser = argparse.ArgumentParser(description='Inicializar la base de datos y opcionalmente sembrar datos de prueba')
    parser.add_argument('--seed', action='store_true', help='Crear un usuario y un viaje de prueba')
    args = parser.parse_args()
    init_db(seed=args.seed)


if __name__ == '__main__':
    main()
