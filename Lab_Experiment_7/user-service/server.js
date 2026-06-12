const express = require('express');
const routes = require('./routes');

const app = express();
const PORT = process.env.PORT || 5001;

// Middleware to parse JSON request bodies
app.use(express.json());

// Routes middleware
app.use(routes);

// Base route for connectivity verification
app.get('/', (req, res) => {
  res.json({
    status: 'online',
    service: 'User Profiles & Activity Logging API (Lab Experiment 7)',
    endpoints: {
      createUser: 'POST /users',
      getUser: 'GET /users/:id',
      logActivity: 'POST /activities',
      getUserActivities: 'GET /activities/:user_id'
    }
  });
});

app.listen(PORT, () => {
  console.log(`User service is running on http://localhost:${PORT}`);
});
