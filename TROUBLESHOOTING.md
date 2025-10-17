# Troubleshooting Guide - Nexus Event Management System

Quick reference for common issues and solutions.

---

## Application Won't Start

### Issue: "Port 5001 is already in use"
```bash
# Solution 1: Kill the process using port 5001
lsof -ti:5001 | xargs kill -9

# Solution 2: Change port in app.py
# Edit line 298: app.run(debug=True, port=5002)
```

### Issue: "Module not found" errors
```bash
# Solution: Activate virtual environment and reinstall
source venv_nexus/bin/activate
pip install -r requirements.txt
```

---

## Database Issues

### Issue: "Access denied for user 'root'"
```bash
# Check MySQL is running
brew services list | grep mysql

# Test connection
mysql -u root -e "SHOW DATABASES;"

# Update password in .env file if needed
```

### Issue: "Database 'event_management' doesn't exist"
```bash
# Create database using SQL file
mysql -u root < database.sql

# Or create manually
mysql -u root -e "CREATE DATABASE event_management;"
```

### Issue: "Table doesn't exist"
```bash
# Recreate tables
mysql -u root event_management < database.sql
```

---

## IDE/Linter Warnings

### Issue: JavaScript lint errors in templates
**Example:** "Property assignment expected" in onclick handlers

**Solution:** These are false positives. The IDE's JavaScript linter doesn't understand Jinja2 syntax. You can:
1. Ignore these warnings (they're not real errors)
2. Configure your IDE to exclude Jinja2 files from JS linting
3. Add inline comments to suppress warnings

---

## Permission Errors

### Issue: "__pycache__ permission denied"
```bash
# Solution: Clean and regenerate cache
chmod -R u+w __pycache__
rm -rf __pycache__
python app.py  # Will regenerate cache
```

### Issue: "Cannot write to database"
```bash
# Check MySQL user permissions
mysql -u root -e "SHOW GRANTS FOR 'root'@'localhost';"
```

---

## Package Issues

### Issue: "cryptography package required"
```bash
# Solution: Install cryptography
source venv_nexus/bin/activate
pip install cryptography
```

### Issue: "No module named 'pymysql'"
```bash
# Solution: Reinstall requirements
source venv_nexus/bin/activate
pip install -r requirements.txt
```

---

## Template Errors

### Issue: "Template not found"
**Solution:** Check template path and name match exactly:
```python
# Correct
render_template('events/list.html')

# Incorrect
render_template('Events/list.html')  # Wrong case
render_template('event/list.html')   # Wrong name
```

### Issue: "Undefined variable in template"
**Solution:** Make sure all variables are passed to template:
```python
return render_template('events/list.html', 
                      events=events,
                      event_count=len(events))
```

---

## Browser Issues

### Issue: "Page not loading"
```bash
# Check if server is running
curl http://localhost:5001

# Check server logs for errors
# Look for error messages in terminal where app.py is running
```

### Issue: "CSS/Styling not working"
**Solution:** Hard refresh browser:
- Chrome/Firefox: Cmd+Shift+R (Mac) or Ctrl+Shift+R (Windows)
- Safari: Cmd+Option+R

---

## Delete Button Not Working

### Issue: Delete button doesn't do anything
**Solution:** Check JavaScript console for errors:
1. Open browser DevTools (F12 or Cmd+Option+I)
2. Go to Console tab
3. Click delete button
4. Look for JavaScript errors

**Common Fix:**
```javascript
// Make sure form.submit() is called
function deleteEvent(id) {
    if (confirm('Are you sure?')) {
        const form = document.getElementById('deleteForm');
        form.action = `/events/${id}/delete`;
        form.submit();  // ← This line is required
    }
}
```

---

## MySQL Workbench Connection

### Issue: "Can't connect to MySQL server"
**Connection Details:**
- Hostname: localhost (or 127.0.0.1)
- Port: 3306
- Username: root
- Password: (leave empty)
- Default Schema: event_management

**Troubleshooting:**
```bash
# Start MySQL service
brew services start mysql

# Check MySQL status
brew services list | grep mysql

# Test connection from terminal
mysql -u root event_management
```

---

## Data Not Saving

### Issue: Form submits but data not saved
**Check:**
1. Database connection is working
2. Form has `method="POST"`
3. CSRF protection if implemented
4. No errors in terminal/console

**Debug:**
```python
# Add debug prints in route
@app.route('/events/create', methods=['POST'])
def event_create():
    print("Form data:", request.form)  # Debug line
    # ... rest of code
```

---

## Performance Issues

### Issue: Application is slow
**Solutions:**
1. Disable SQL logging in production:
   ```python
   # In config.py
   SQLALCHEMY_ECHO = False
   ```

2. Add database indexes (already done in schema)

3. Limit number of records queried:
   ```python
   events = Event.query.limit(100).all()
   ```

---

## Quick Diagnostic Commands

```bash
# Check if virtual environment is activated
which python  # Should show venv_nexus path

# Test Python imports
python -c "import app, models, config; print('OK')"

# Test database connection
mysql -u root -e "USE event_management; SELECT COUNT(*) FROM events;"

# Check Flask app health
curl -I http://localhost:5001

# View recent MySQL logs
tail -f /opt/homebrew/var/mysql/*.err

# Test all routes
python test_app.py
```

---

## Environment Reset

If all else fails, reset the environment:

```bash
# 1. Backup your .env file
cp .env .env.backup

# 2. Remove virtual environment
rm -rf venv_nexus

# 3. Create fresh virtual environment
python3 -m venv venv_nexus

# 4. Activate and install
source venv_nexus/bin/activate
pip install -r requirements.txt

# 5. Restore .env and restart
cp .env.backup .env
python app.py
```

---

## Getting Help

### Check Logs
1. **Flask logs:** Terminal where app.py is running
2. **MySQL logs:** `/opt/homebrew/var/mysql/*.err`
3. **Browser console:** DevTools → Console tab

### Debug Mode
Flask debug mode is enabled by default and shows detailed error pages.

### Test Suite
Run the comprehensive test:
```bash
python test_app.py
```

---

## Common MySQL Commands

```sql
-- View all databases
SHOW DATABASES;

-- Select database
USE event_management;

-- View tables
SHOW TABLES;

-- View table structure
DESCRIBE events;

-- Count records
SELECT COUNT(*) FROM events;

-- View recent data
SELECT * FROM events ORDER BY created_at DESC LIMIT 5;

-- Clear all data (careful!)
TRUNCATE TABLE bookings;
TRUNCATE TABLE guests;
TRUNCATE TABLE events;

-- Reimport sample data
SOURCE database.sql;
```

---

## Still Having Issues?

1. ✅ Run `python test_app.py` for comprehensive diagnostics
2. ✅ Check `ERROR_CHECK_REPORT.md` for known issues
3. ✅ Review terminal output for error messages
4. ✅ Check browser console for JavaScript errors
5. ✅ Verify MySQL is running and accessible

---

**Last Updated:** October 13, 2025
