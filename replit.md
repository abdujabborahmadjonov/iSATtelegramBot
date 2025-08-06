# Telegram Referral Bot

## Overview

A Telegram bot that implements a referral system where users earn rewards by inviting friends. Users receive a unique referral link and need to achieve a specified number of successful referrals to unlock access to a private channel. The bot features an interactive interface with inline buttons, comprehensive admin panel, real-time referral notifications, and robust tracking that prevents cheating attempts.

## Recent Changes (August 6, 2025)

- **Added Inline Button Interface**: Users now interact through three main buttons (Status, Get Referral Link, Help) for improved UX
- **Enhanced Referral Notifications**: When someone joins through a referral link, both the new user and referrer receive immediate notifications
- **Comprehensive Admin Panel**: Complete admin dashboard with 6 specialized functions
- **Improved Welcome Messages**: New users are clearly informed when they've been invited by someone vs. joining independently
- **Real-time Status Updates**: All interactions update dynamically without requiring command re-entry
- **Mandatory Channel Subscription**: Users must join @isat800 channel before accessing the bot
- **Dedicated Admin Command**: Added `/admin` command for quick access to admin panel

### Enhanced Admin Panel Features

- **📊 Statistics**: Comprehensive metrics including success rates, user breakdowns, and averages
- **👥 Recent Users**: Last 10 users with their referral sources and status
- **🏆 Top Referrers**: Leaderboard showing most successful referrers with medals
- **🔗 Referral Tree**: Visual representation of referral relationships and chains
- **🗑️ Clear Database**: One-click database reset functionality
- **🔄 Refresh**: Return to main admin menu

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Bot Framework
- **Python Telegram Bot Library**: Uses `python-telegram-bot` for handling Telegram API interactions
- **Async Handler Pattern**: Implements asynchronous command handlers for responsive bot interactions
- **Command-based Interface**: Supports commands like `/start`, `/progress`, `/help`, `/admin_stats`, and dedicated `/admin` command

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
- **Admin Controls**: Special privileges for designated admin user (abduajbbor_ahmadjonov)
- **Database Management**: Admin can clear entire database via bot command
- **Statistics Dashboard**: Admin access to referral statistics and user data
- **Dedicated Admin Command**: `/admin` command provides quick access to admin panel
- **Channel Subscription Enforcement**: Mandatory subscription to @isat800 channel before bot access
- **Updated Admin User**: Changed admin to user ID 6496829456 for reliable identification
- **Private Channel Integration**: Connected to "IELTS | SAT with ABDUJABBOR" private channel with dynamic one-time invite links
- **One-Time Invite System**: Each winner receives a fresh, single-use invite link to prevent sharing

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