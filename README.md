🤖 ALL IN ONE BOT - SETUP GUIDE
Made by starrlightz12

STEP 1 - GET YOUR TOKEN

1. Go to https://discord.com/developers
2. Click "New Application" > Name it anything
3. Go to "Bot" on left side > Click "Reset Token" > Copy token
4. NEVER share this token with anyone

STEP 2 - ADD TOKEN

1. Open main.py
2. Find this line at the bottom:
   bot.run("YOUR_BOT_TOKEN_HERE")
3. Replace YOUR_BOT_TOKEN_HERE with your token
   Example: bot.run("MTI4MzU2...")
4. Save the file

STEP 3 - INSTALL

Open terminal / command prompt and type:
pip install -r requirements.txt

Then run:
python main.py

STEP 4 - INVITE BOT

1. In Developer Portal > OAuth2 > URL Generator
2. Tick: bot + applications.commands
3. Tick Permissions: Administrator
4. Copy the URL, paste in browser, invite to your server

COMMANDS

Type / in Discord to see all commands

Moderation: /kick /ban /unban /mute /unmute /warn /warnings /clear /slowmode /lock /unlock
Welcome: /setwelcome /setwelcomemessage /setautorole
Economy: /balance /daily /work /gamble /slots /pay /leaderboard
Fun: /coinflip /dice /8ball /poll /giveaway
Info: /help /ping

Welcome Example:
 /setwelcome #welcome
 /setwelcomemessage Welcome {user} to {server}! You are number {count}
 /setautorole @Member

NEED HELP?

DM starrlightz12 on Discord