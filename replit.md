# Telegram Referral Bot

## Overview

A Telegram bot that implements a referral system where users earn rewards by inviting friends. Users receive a unique referral link and need to achieve a specified number of successful referrals to unlock access to a private channel. The bot tracks referral relationships, prevents self-referrals and duplicate referrals, and provides progress tracking for users.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Bot Framework
- **Python Telegram Bot Library**: Uses `python-telegram-bot` for handling Telegram API interactions
- **Async Handler Pattern**: Implements asynchronous command handlers for responsive bot interactions
- **Command-based Interface**: Supports commands like `/start`, `/progress`, `/help`, and admin-only `/admin_stats`

### Data Storage
- **JSON File Database**: Simple file-based storage using `referral_data.json` for persistence
- **In-memory Operations**: Data loaded into memory for fast access during runtime
- **Two-tier Data Structure**: 
  - User records tracking referral counts, referrer relationships, and reward status
  - Referral relationship mapping to prevent circular or duplicate referrals

### Referral System Logic
- **Unique Link Generation**: Each user gets a referral link with their user ID as parameter
- **Referral Validation**: Prevents self-referrals and duplicate referrals from same user
- **Progress Tracking**: Tracks current referrals against required threshold
- **Reward Distribution**: Automatic private channel access upon reaching referral goal

### Administrative Features
- **Admin Controls**: Special privileges for designated admin user
- **Database Management**: Admin can clear entire database via bot command
- **Statistics Dashboard**: Admin access to referral statistics and user data

### Configuration Management
- **Centralized Config**: All bot settings, messages, and thresholds in single config file
- **Environment Separation**: Bot token and sensitive data clearly separated
- **Customizable Thresholds**: Easy adjustment of required referral counts and reward criteria

## External Dependencies

### Telegram Bot API
- **python-telegram-bot**: Primary library for Telegram bot functionality
- **Webhook/Polling**: Currently configured for polling mode for message updates

### Data Persistence
- **JSON File Storage**: Local file system for storing user and referral data
- **No External Database**: Self-contained storage solution requiring no additional services

### Telegram Services
- **Bot Token Authentication**: Requires valid Telegram bot token for API access
- **Private Channel Integration**: Links to Telegram private channels as rewards
- **User ID Integration**: Leverages Telegram user IDs for unique identification

### Python Standard Library
- **Logging Module**: Built-in logging for debugging and monitoring
- **JSON Module**: Native JSON handling for data serialization
- **OS Module**: File system operations for database management