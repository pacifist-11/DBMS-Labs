const express = require('express');
const router = express.Router();
const { User, Activity } = require('./db');

// POST /users: Add a new user profile to the database
router.post('/users', async (req, res) => {
  try {
    const { username, email, profile } = req.body;
    if (!username || !email) {
      return res.status(400).json({ error: 'Username and email are required.' });
    }

    const newUser = new User({
      username,
      email,
      profile: profile || {}
    });

    const savedUser = await newUser.save();
    res.status(201).json(savedUser);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// GET /users/:id: Find a specific user by their ID
router.get('/users/:id', async (req, res) => {
  try {
    const user = await User.findById(req.params.id);
    if (!user) {
      return res.status(404).json({ error: 'User not found.' });
    }
    res.json(user);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// POST /activities: Save a new activity log (e.g. "User logged in")
router.post('/activities', async (req, res) => {
  try {
    const { user_id, action } = req.body;
    if (!user_id || !action) {
      return res.status(400).json({ error: 'user_id and action are required.' });
    }

    const newActivity = new Activity({
      user_id,
      action
    });

    const savedActivity = await newActivity.save();
    res.status(201).json(savedActivity);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// GET /activities/:user_id: List all past actions for a specific user
router.get('/activities/:user_id', async (req, res) => {
  try {
    const activities = await Activity.find({ user_id: req.params.user_id }).sort({ timestamp: -1 });
    res.json(activities);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

module.exports = router;
