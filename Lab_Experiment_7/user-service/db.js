const mongoose = require('mongoose');

// Default connection string to local MongoDB database
const MONGODB_URI = process.env.MONGODB_URI || 'mongodb://127.0.0.1:27017/user_db';

// Connect to MongoDB
mongoose.connect(MONGODB_URI)
  .then(() => console.log('MongoDB connected successfully.'))
  .catch(err => {
    console.error('MongoDB connection error:', err.message);
    console.log('Server is running, but database operations will fail until MongoDB is started.');
  });

// 1. User Schema: username, email, and flexible profile object
const userSchema = new mongoose.Schema({
  username: {
    type: String,
    required: true,
    trim: true
  },
  email: {
    type: String,
    required: true,
    unique: true,
    trim: true
  },
  profile: {
    type: mongoose.Schema.Types.Mixed, // Allows a flexible object with bios, social links, etc.
    default: {}
  }
});

// 2. Activity Schema: user_id, action (e.g. "VIEW_BOOK"), and timestamp
const activitySchema = new mongoose.Schema({
  user_id: {
    type: String, // String format to support any user ID formats
    required: true,
    index: true
  },
  action: {
    type: String,
    required: true
  },
  timestamp: {
    type: Date,
    default: Date.now
  }
});

const User = mongoose.model('User', userSchema);
const Activity = mongoose.model('Activity', activitySchema);

module.exports = {
  User,
  Activity
};
