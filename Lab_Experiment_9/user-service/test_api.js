// Automated Test Script for Lab Experiment 7: User Profiles & Activity Logging
// Monkey-patches Mongoose models to verify Express routes in-memory without a running MongoDB database.

const db = require('./db');

// In-memory datastores
const usersDb = {};
const activitiesDb = [];
let mockUserIdCounter = 1;
let mockActivityIdCounter = 1;

// Override Mongoose User Model for testing
class MockUser {
  constructor(data) {
    this.username = data.username;
    this.email = data.email;
    this.profile = data.profile || {};
  }

  async save() {
    this._id = `mock_user_${mockUserIdCounter++}`;
    usersDb[this._id] = this;
    return this;
  }
}
MockUser.findById = async (id) => {
  return usersDb[id] || null;
};

// Override Mongoose Activity Model for testing
class MockActivity {
  constructor(data) {
    this.user_id = data.user_id;
    this.action = data.action;
    this.timestamp = new Date();
  }

  async save() {
    this._id = `mock_activity_${mockActivityIdCounter++}`;
    activitiesDb.push(this);
    return this;
  }
}
MockActivity.find = (filter) => {
  return {
    sort: () => {
      // Return filtered in-memory logs
      return activitiesDb.filter(act => act.user_id === filter.user_id);
    }
  };
};

// Patch the exported models with the mock classes
db.User = MockUser;
db.Activity = MockActivity;

// Load routes & setup express application
const express = require('express');
const routes = require('./routes');
const app = express();
app.use(express.json());
app.use(routes);

const PORT = 5002;
const server = app.listen(PORT, async () => {
  console.log("================================================================");
  console.log("          STARTING LAB EXPERIMENT 7 VERIFICATION TESTS          ");
  console.log("================================================================");
  
  try {
    // Test 1: User Registration
    console.log('\n[Test 1] Testing User profile creation (POST /users)...');
    let res = await fetch(`http://localhost:${PORT}/users`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        username: 'alice_smith',
        email: 'alice@example.com',
        profile: { bio: 'Avid reader', age: 24, linkedin: 'linkedin.com/in/alice' }
      })
    });
    console.log(`Status code: ${res.status}`);
    let user = await res.json();
    console.log('Created user payload:', user);
    if (res.status !== 201 || !user._id || user.username !== 'alice_smith') {
      throw new Error('User creation assertion failed.');
    }
    console.log('-> SUCCESS');

    // Test 2: Find user profile by ID
    console.log('\n[Test 2] Testing Find User Profile (GET /users/:id)...');
    res = await fetch(`http://localhost:${PORT}/users/${user._id}`);
    console.log(`Status code: ${res.status}`);
    let fetchedUser = await res.json();
    console.log('Fetched user payload:', fetchedUser);
    if (res.status !== 200 || fetchedUser.username !== 'alice_smith' || fetchedUser.profile.bio !== 'Avid reader') {
      throw new Error('Find user assertion failed.');
    }
    console.log('-> SUCCESS');

    // Test 3: Log user activity
    console.log('\n[Test 3] Testing Log Activity (POST /activities)...');
    res = await fetch(`http://localhost:${PORT}/activities`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        user_id: user._id,
        action: 'VIEW_BOOK'
      })
    });
    console.log(`Status code: ${res.status}`);
    let activity = await res.json();
    console.log('Logged activity payload:', activity);
    if (res.status !== 201 || activity.action !== 'VIEW_BOOK') {
      throw new Error('Activity logging assertion failed.');
    }
    console.log('-> SUCCESS');

    // Test 4: Retrieve user activities
    console.log('\n[Test 4] Testing Retrieve Activities (GET /activities/:user_id)...');
    res = await fetch(`http://localhost:${PORT}/activities/${user._id}`);
    console.log(`Status code: ${res.status}`);
    let activities = await res.json();
    console.log('User activities returned:', activities);
    if (res.status !== 200 || !Array.isArray(activities) || activities.length !== 1 || activities[0].action !== 'VIEW_BOOK') {
      throw new Error('Activities retrieval assertion failed.');
    }
    console.log('-> SUCCESS');

    console.log('\n================================================================');
    console.log('  ALL LAB 7 USER SERVICE ROUTE TESTS PASSED SUCCESSFULLY! COMPLIANT.');
    console.log('================================================================');
    
    server.close(() => {
      const mongoose = require('mongoose');
      mongoose.disconnect().then(() => {
        process.exit(0);
      });
    });

  } catch (error) {
    console.error('\n[ERROR] Test execution failed:', error.message);
    server.close(() => {
      const mongoose = require('mongoose');
      mongoose.disconnect().then(() => {
        process.exit(1);
      });
    });
  }
});
