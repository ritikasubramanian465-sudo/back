const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const morgan = require('morgan');
const rateLimit = require('express-rate-limit');
require('dotenv').config();

const app = express();
const PORT = process.env.PORT || 5000;

// Import configuration
const { initFirebase } = require('./config/firebase');
const { metricsMiddleware, getMetrics } = require('./utils/metrics');
initFirebase();

// Middlewares
app.use(metricsMiddleware);
app.use(express.json());
app.use(express.urlencoded({ extended: true }));
app.use(helmet());
app.use(cors());
app.use(morgan('dev'));

// Rate limiting
const limiter = rateLimit({
    windowMs: 15 * 60 * 1000,
    max: 100, // 100 requests per IP per 15 minutes
    message: { error: "Too many requests from this IP, please try again later" }
});
app.use(limiter);

// Health check and metrics
app.get('/metrics', (req, res) => {
    res.json(getMetrics());
});

// Import Routes
app.use('/auth', require('./routes/authRoutes'));
app.use('/posts', require('./routes/postRoutes'));
app.use('/comments', require('./routes/commentRoutes'));
app.use('/messages', require('./routes/messageRoutes'));
app.use('/likes', require('./routes/likeRoutes'));
app.use('/admin', require('./routes/adminRoutes'));

// Global Error Handler
app.use((err, req, res, next) => {
    console.error(err.stack);
    res.status(500).json({ error: 'Internal Server Error', message: err.message });
});

app.listen(PORT, () => {
    console.log(`Node.js server running on port ${PORT}`);
});
