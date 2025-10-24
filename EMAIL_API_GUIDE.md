# Email API Configuration Guide

## Overview
Your AnemoCheck application now supports multiple email service providers via REST API, which provides better hosting compatibility compared to traditional SMTP.

## Supported Email Providers

### 1. SendGrid (Recommended)
- **Website**: https://sendgrid.com/
- **Free Tier**: 100 emails/day
- **Setup**:
  1. Create a SendGrid account
  2. Verify your sender email address
  3. Generate an API key
  4. Use the API key in your AnemoCheck settings

### 2. Mailgun
- **Website**: https://www.mailgun.com/
- **Free Tier**: 5,000 emails/month for 3 months
- **Setup**:
  1. Create a Mailgun account
  2. Add and verify your domain
  3. Get your API key from the dashboard
  4. Use the API key in your AnemoCheck settings

### 3. Resend
- **Website**: https://resend.com/
- **Free Tier**: 3,000 emails/month
- **Setup**:
  1. Create a Resend account
  2. Verify your domain
  3. Generate an API key
  4. Use the API key in your AnemoCheck settings

### 4. Mailjet
- **Website**: https://www.mailjet.com/
- **Free Tier**: 6,000 emails/month
- **Setup**:
  1. Create a Mailjet account
  2. Verify your sender email
  3. Get your API key and secret key
  4. Use format: `api_key:secret_key` in your AnemoCheck settings

### 5. Amazon SES
- **Website**: https://aws.amazon.com/ses/
- **Free Tier**: 62,000 emails/month (if sent from EC2)
- **Setup**:
  1. Create an AWS account
  2. Verify your sender email/domain
  3. Generate access keys
  4. Use the access key in your AnemoCheck settings

## Configuration Steps

1. **Choose a Provider**: Select one of the supported email providers above
2. **Create Account**: Sign up for the chosen service
3. **Verify Sender**: Verify your sender email address or domain
4. **Get API Key**: Generate an API key from your provider's dashboard
5. **Configure AnemoCheck**:
   - Go to Admin Panel → System Settings
   - Select your email provider
   - Enter your API key
   - Enter your verified sender email address
   - Enter a display name for outgoing emails
   - Enable email notifications

## Fallback Behavior

The system is designed to be robust:
- **Primary**: Uses email API if configured
- **Fallback**: Uses SMTP if API fails or is not configured
- **Development**: Shows email content in console if both fail

## Benefits of Email API vs SMTP

### Email API Advantages:
- ✅ Better hosting compatibility (no blocked ports)
- ✅ Higher deliverability rates
- ✅ Built-in analytics and tracking
- ✅ Better spam protection
- ✅ Easier to scale
- ✅ More reliable delivery

### SMTP Disadvantages:
- ❌ Often blocked by hosting providers
- ❌ Lower deliverability rates
- ❌ More complex authentication
- ❌ Limited analytics
- ❌ Harder to troubleshoot

## Troubleshooting

### Common Issues:
1. **"Email API not configured"**: Make sure you've entered both API key and sender email
2. **"Invalid API key"**: Verify your API key is correct and active
3. **"Sender not verified"**: Verify your sender email address with your provider
4. **"Rate limit exceeded"**: Check your provider's sending limits

### Testing:
- Use the "Test Email" button in the admin panel
- Check the application logs for detailed error messages
- Verify your provider's dashboard for delivery status

## Security Notes

- Keep your API keys secure and never share them
- Use environment variables for production deployments
- Regularly rotate your API keys
- Monitor your email usage and costs

## Support

If you encounter issues:
1. Check the application logs
2. Verify your provider's documentation
3. Test with a simple email first
4. Contact your hosting provider if SMTP is blocked
