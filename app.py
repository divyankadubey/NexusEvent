from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from models import db, Event, Guest, Booking
from config import Config
from datetime import datetime
from sqlalchemy import func

app = Flask(__name__)
app.config.from_object(Config)

# Initialize database
db.init_app(app)

# Create tables if they don't exist
with app.app_context():
    db.create_all()


# Dashboard Route
@app.route('/')
def dashboard():
    """Main dashboard showing overview of all events"""
    total_events = Event.query.count()
    upcoming_events = Event.query.filter(Event.event_date >= datetime.now().date()).count()
    total_guests = Guest.query.count()
    total_bookings = Booking.query.count()
    
    # Get recent events
    recent_events = Event.query.order_by(Event.created_at.desc()).limit(5).all()
    
    # Calculate total budget
    total_budget = db.session.query(func.sum(Event.budget)).scalar() or 0
    
    # RSVP statistics
    rsvp_stats = {
        'accepted': Guest.query.filter_by(rsvp_status='Accepted').count(),
        'pending': Guest.query.filter_by(rsvp_status='Pending').count(),
        'declined': Guest.query.filter_by(rsvp_status='Declined').count()
    }
    
    return render_template('dashboard.html', 
                         total_events=total_events,
                         upcoming_events=upcoming_events,
                         total_guests=total_guests,
                         total_bookings=total_bookings,
                         recent_events=recent_events,
                         total_budget=total_budget,
                         rsvp_stats=rsvp_stats)


# ============= EVENT ROUTES =============

@app.route('/events')
def events_list():
    """List all events"""
    events = Event.query.order_by(Event.event_date.desc()).all()
    return render_template('events/list.html', events=events)


@app.route('/events/create', methods=['GET', 'POST'])
def event_create():
    """Create a new event"""
    if request.method == 'POST':
        try:
            event = Event(
                name=request.form['name'],
                description=request.form.get('description'),
                event_date=datetime.strptime(request.form['event_date'], '%Y-%m-%d').date(),
                event_time=datetime.strptime(request.form['event_time'], '%H:%M').time() if request.form.get('event_time') else None,
                location=request.form.get('location'),
                budget=float(request.form.get('budget', 0)),
                status=request.form.get('status', 'Planning')
            )
            db.session.add(event)
            db.session.commit()
            flash('Event created successfully!', 'success')
            return redirect(url_for('events_list'))
        except Exception as e:
            flash(f'Error creating event: {str(e)}', 'error')
            db.session.rollback()
    
    return render_template('events/create.html')


@app.route('/events/<int:id>')
def event_detail(id):
    """View event details"""
    event = Event.query.get_or_404(id)
    guests = Guest.query.filter_by(event_id=id).all()
    bookings = Booking.query.filter_by(event_id=id).all()
    
    # Calculate total booking cost
    total_booking_cost = sum([float(b.cost) for b in bookings])
    
    return render_template('events/detail.html', 
                         event=event, 
                         guests=guests, 
                         bookings=bookings,
                         total_booking_cost=total_booking_cost)


@app.route('/events/<int:id>/edit', methods=['GET', 'POST'])
def event_edit(id):
    """Edit an event"""
    event = Event.query.get_or_404(id)
    
    if request.method == 'POST':
        try:
            event.name = request.form['name']
            event.description = request.form.get('description')
            event.event_date = datetime.strptime(request.form['event_date'], '%Y-%m-%d').date()
            event.event_time = datetime.strptime(request.form['event_time'], '%H:%M').time() if request.form.get('event_time') else None
            event.location = request.form.get('location')
            event.budget = float(request.form.get('budget', 0))
            event.status = request.form.get('status', 'Planning')
            
            db.session.commit()
            flash('Event updated successfully!', 'success')
            return redirect(url_for('event_detail', id=id))
        except Exception as e:
            flash(f'Error updating event: {str(e)}', 'error')
            db.session.rollback()
    
    return render_template('events/edit.html', event=event)


@app.route('/events/<int:id>/delete', methods=['POST'])
def event_delete(id):
    """Delete an event"""
    try:
        event = Event.query.get_or_404(id)
        db.session.delete(event)
        db.session.commit()
        flash('Event deleted successfully!', 'success')
    except Exception as e:
        flash(f'Error deleting event: {str(e)}', 'error')
        db.session.rollback()
    
    return redirect(url_for('events_list'))


# ============= GUEST ROUTES =============

@app.route('/guests')
def guests_list():
    """List all guests"""
    guests = Guest.query.order_by(Guest.created_at.desc()).all()
    return render_template('guests/list.html', guests=guests)


@app.route('/guests/create', methods=['GET', 'POST'])
def guest_create():
    """Create a new guest"""
    if request.method == 'POST':
        try:
            guest = Guest(
                event_id=int(request.form['event_id']),
                name=request.form['name'],
                email=request.form.get('email'),
                phone=request.form.get('phone'),
                rsvp_status=request.form.get('rsvp_status', 'Pending'),
                guest_count=int(request.form.get('guest_count', 1)),
                dietary_requirements=request.form.get('dietary_requirements')
            )
            db.session.add(guest)
            db.session.commit()
            flash('Guest added successfully!', 'success')
            return redirect(url_for('guests_list'))
        except Exception as e:
            flash(f'Error adding guest: {str(e)}', 'error')
            db.session.rollback()
    
    events = Event.query.all()
    return render_template('guests/create.html', events=events)


@app.route('/guests/<int:id>/edit', methods=['GET', 'POST'])
def guest_edit(id):
    """Edit a guest"""
    guest = Guest.query.get_or_404(id)
    
    if request.method == 'POST':
        try:
            guest.event_id = int(request.form['event_id'])
            guest.name = request.form['name']
            guest.email = request.form.get('email')
            guest.phone = request.form.get('phone')
            guest.rsvp_status = request.form.get('rsvp_status', 'Pending')
            guest.guest_count = int(request.form.get('guest_count', 1))
            guest.dietary_requirements = request.form.get('dietary_requirements')
            
            db.session.commit()
            flash('Guest updated successfully!', 'success')
            return redirect(url_for('guests_list'))
        except Exception as e:
            flash(f'Error updating guest: {str(e)}', 'error')
            db.session.rollback()
    
    events = Event.query.all()
    return render_template('guests/edit.html', guest=guest, events=events)


@app.route('/guests/<int:id>/delete', methods=['POST'])
def guest_delete(id):
    """Delete a guest"""
    try:
        guest = Guest.query.get_or_404(id)
        db.session.delete(guest)
        db.session.commit()
        flash('Guest deleted successfully!', 'success')
    except Exception as e:
        flash(f'Error deleting guest: {str(e)}', 'error')
        db.session.rollback()
    
    return redirect(url_for('guests_list'))


# ============= BOOKING ROUTES =============

@app.route('/bookings')
def bookings_list():
    """List all bookings"""
    bookings = Booking.query.order_by(Booking.created_at.desc()).all()
    return render_template('bookings/list.html', bookings=bookings)


@app.route('/bookings/create', methods=['GET', 'POST'])
def booking_create():
    """Create a new booking"""
    if request.method == 'POST':
        try:
            booking = Booking(
                event_id=int(request.form['event_id']),
                booking_type=request.form['booking_type'],
                vendor_name=request.form['vendor_name'],
                description=request.form.get('description'),
                cost=float(request.form.get('cost', 0)),
                booking_date=datetime.strptime(request.form['booking_date'], '%Y-%m-%d').date() if request.form.get('booking_date') else None,
                status=request.form.get('status', 'Pending'),
                contact_info=request.form.get('contact_info'),
                notes=request.form.get('notes')
            )
            db.session.add(booking)
            db.session.commit()
            flash('Booking created successfully!', 'success')
            return redirect(url_for('bookings_list'))
        except Exception as e:
            flash(f'Error creating booking: {str(e)}', 'error')
            db.session.rollback()
    
    events = Event.query.all()
    return render_template('bookings/create.html', events=events)


@app.route('/bookings/<int:id>/edit', methods=['GET', 'POST'])
def booking_edit(id):
    """Edit a booking"""
    booking = Booking.query.get_or_404(id)
    
    if request.method == 'POST':
        try:
            booking.event_id = int(request.form['event_id'])
            booking.booking_type = request.form['booking_type']
            booking.vendor_name = request.form['vendor_name']
            booking.description = request.form.get('description')
            booking.cost = float(request.form.get('cost', 0))
            booking.booking_date = datetime.strptime(request.form['booking_date'], '%Y-%m-%d').date() if request.form.get('booking_date') else None
            booking.status = request.form.get('status', 'Pending')
            booking.contact_info = request.form.get('contact_info')
            booking.notes = request.form.get('notes')
            
            db.session.commit()
            flash('Booking updated successfully!', 'success')
            return redirect(url_for('bookings_list'))
        except Exception as e:
            flash(f'Error updating booking: {str(e)}', 'error')
            db.session.rollback()
    
    events = Event.query.all()
    return render_template('bookings/edit.html', booking=booking, events=events)


@app.route('/bookings/<int:id>/delete', methods=['POST'])
def booking_delete(id):
    """Delete a booking"""
    try:
        booking = Booking.query.get_or_404(id)
        db.session.delete(booking)
        db.session.commit()
        flash('Booking deleted successfully!', 'success')
    except Exception as e:
        flash(f'Error deleting booking: {str(e)}', 'error')
        db.session.rollback()
    
    return redirect(url_for('bookings_list'))


if __name__ == '__main__':
    app.run(debug=True, port=5001)
