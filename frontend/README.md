# AI-Powered Skill Gap Analyst - Frontend

🎨 **Modern Next.js 14 application providing an intuitive interface for AI-powered skill gap analysis and career development**

## 🎯 Overview

This frontend delivers a seamless user experience for CV analysis, skill gap identification, and career development planning through an elegant, responsive interface that visualizes complex AI workflows in real-time.

### Key Features
- **🚀 Modern UI**: Built with Next.js 14 and Tailwind CSS for optimal performance
- **🔄 Real-time Workflow**: Live visualization of multi-agent AI processing
- **📁 Smart File Upload**: Drag & drop CV upload with validation and preview
- **📊 Interactive Dashboard**: Comprehensive results with tabbed navigation
- **📈 Market Intelligence**: Real-time job market insights and salary data
- **📄 PDF Generation**: Client-side report generation (no backend dependency)
- **📱 Responsive Design**: Optimized for desktop, tablet, and mobile devices

## 🛠️ Technology Stack

### Core Framework
- **Next.js 14** - React framework with App Router
- **React 18** - Modern React with hooks and suspense
- **JavaScript** - ES6+ without TypeScript for simplicity

### Styling & UI
- **Tailwind CSS** - Utility-first CSS framework
- **Font Awesome** - Comprehensive icon library
- **Custom CSS Variables** - Consistent design system

### Key Libraries
- **Axios** - HTTP client for API communication
- **jsPDF** - Client-side PDF generation
- **React Dropzone** - File upload with drag & drop
- **React Hot Toast** - Elegant notifications

## 📁 Project Structure

```
frontend/
├── src/
│   ├── app/                    # Next.js 14 App Router
│   │   ├── globals.css         # Global styles and design system
│   │   ├── layout.js           # Root layout with metadata
│   │   └── page.js             # Main application page
│   ├── components/             # React components
│   │   ├── Header.js           # Application header
│   │   ├── UploadSection.js    # CV upload interface
│   │   ├── WorkflowSection.js  # Multi-agent workflow visualization
│   │   ├── ResultsSection.js   # Analysis results dashboard
│   │   ├── SettingsModal.js    # Configuration modal
│   │   └── ui/                 # Reusable UI components
│   ├── library/                # Utilities and services
│   │   ├── api.js              # Backend API client
│   │   ├── pdfGenerator.js     # PDF generation utilities
│   │   └── utils.js            # Helper functions
│   └── hooks/                  # Custom React hooks
├── public/                     # Static assets
├── package.json               # Dependencies and scripts
├── tailwind.config.js         # Tailwind CSS configuration
├── postcss.config.js          # PostCSS configuration
└── next.config.js             # Next.js configuration
```

## 🚀 Quick Start

### Prerequisites
- **Node.js 18+** (LTS recommended)
- **npm** or **yarn** package manager
- **Backend API** running on http://localhost:8000

### Installation

1. **Install dependencies**:
   ```bash
   cd frontend
   npm install
   ```

2. **Environment setup**:
   ```bash
   cp .env.local.example .env.local
   ```
   
   Edit `.env.local` and configure:
   ```env
   NEXT_PUBLIC_API_URL=http://localhost:8000
   ```

3. **Start development server**:
   ```bash
   npm run dev
   ```

4. **Open application**:
   Navigate to [http://localhost:3000](http://localhost:3000)


### Environment Variables
```bash
# .env.local
NEXT_PUBLIC_API_URL=http://localhost:8000  # Backend API URL
```

## 🧩 Component Architecture

### Core Components

#### 🔝 **Header.js**
- Application branding and navigation
- Responsive design with mobile menu
- Settings modal trigger

#### 📁 **UploadSection.js**
```javascript
// Key features:
- Drag & drop file upload
- File validation (PDF, TXT)
- Target role input
- Upload progress tracking
- File preview and metadata
```

#### 🔄 **WorkflowSection.js**
```javascript
// Multi-agent workflow visualization:
- Real-time progress tracking
- Sequential agent execution display
- Live output streaming
- Execution timing and metrics
- Error handling and recovery
```

#### 📊 **ResultsSection.js**
```javascript
// Comprehensive results dashboard:
- Tabbed interface (Overview, Gaps, Recommendations, Market)
- Interactive data visualization
- PDF generation buttons
- Responsive grid layouts
- Real-time status updates
```

#### ⚙️ **SettingsModal.js**
- API configuration
- Theme preferences
- Export settings
- Debug options

### Workflow Components Flow
```
UploadSection → WorkflowSection → ResultsSection
     ↓               ↓                ↓
File Upload    Real-time AI      Interactive
& Validation   Processing        Dashboard
```

## 🌐 API Integration

### API Client (`library/api.js`)
```javascript
// Centralized HTTP client with:
- Axios configuration
- Error handling
- Request/response interceptors
- Timeout management
- Progress tracking
```

### Key API Methods
```javascript
// Core workflow methods:
api.uploadCV(formData)                    // Upload CV file
api.performGapAnalysis(analysisData)      // Analyze skill gaps
api.getMarketIntelligence(marketData)     // Get market insights

// Utility methods:
api.getHealth()                           // Health check
api.testConnection()                      // Connection test
```

## 📄 PDF Generation

### Frontend PDF Generation (`library/pdfGenerator.js`)
```javascript
// Client-side PDF creation:
generateAnalysisReport(data, name, role)  // Full detailed report
generateQuickSummary(data, name)          // Condensed summary

// Features:
- No backend dependency
- Dynamic content rendering
- Professional formatting
- Automatic download
```

### PDF Content Structure
1. **Header**: Candidate info and generation date
2. **Skills Summary**: Extracted skills and counts
3. **Strengths Analysis**: Detailed strength assessment
4. **Skill Gaps**: Critical gaps with priorities
5. **Recommendations**: Learning paths and resources
6. **Market Intelligence**: Salary data and demand trends
7. **Timeline**: Career readiness assessment

## 🎨 Design System

### Color Palette
```css
/* Custom CSS Variables */
:root {
  --primary: #3b82f6;      /* Blue primary */
  --secondary: #8b5cf6;    /* Purple secondary */
  --warning: #f59e0b;      /* Orange warning */
  --success: #10b981;      /* Green success */
  --slate-900: #0f172a;    /* Dark background */
  --slate-800: #1e293b;    /* Card background */
}
```

### Typography
- **Font Family**: System fonts with fallbacks
- **Font Sizes**: Responsive scale (text-sm to text-4xl)
- **Font Weights**: Regular, medium, semibold, bold

### Layout System
- **Responsive Grid**: CSS Grid and Flexbox
- **Spacing**: Tailwind spacing scale (1-96)
- **Breakpoints**: sm, md, lg, xl, 2xl

## 🔧 Development

### Available Scripts
```bash
npm run dev        # Start development server
npm run build      # Build production bundle
npm run start      # Start production server
npm run lint       # Run ESLint
```

### Development Workflow
1. **Component Development**: Create in `src/components/`
2. **Styling**: Use Tailwind classes with custom CSS variables
3. **API Integration**: Add methods to `library/api.js`
4. **Testing**: Manual testing with backend integration

### Code Style
- **ES6+ JavaScript** (no TypeScript)
- **Functional Components** with hooks
- **Tailwind CSS** for styling
- **Modular Architecture** with clear separation

## 📱 Responsive Design

### Breakpoint Strategy
```javascript
// Tailwind breakpoints:
sm: 640px   // Small tablets
md: 768px   // Tablets
lg: 1024px  // Small laptops
xl: 1280px  // Laptops
2xl: 1536px // Large screens
```

### Mobile Optimizations
- Touch-friendly interfaces
- Optimized file upload for mobile
- Responsive navigation
- Adapted typography and spacing

## 🚀 Production Deployment

### Build Process
```bash
# Create optimized production build
npm run build

# Start production server
npm start
```

### Deployment Platforms
- **Vercel** (Recommended for Next.js)
- **Netlify** 
- **AWS Amplify**
- **Docker** containers

### Environment Configuration
```bash
# Production environment variables
NEXT_PUBLIC_API_URL=https://your-api-domain.com
```

## 🧪 Testing

### Manual Testing Checklist
- [X] File upload functionality
- [X] Workflow visualization
- [X] Results dashboard navigation
- [X] PDF generation
- [X] Responsive design
- [X] Error handling

### Browser Compatibility
- **Chrome**: Latest 2 versions
- **Firefox**: Latest 2 versions  
- **Safari**: Latest 2 versions
- **Edge**: Latest 2 versions

## 🛠️ Troubleshooting

### Common Issues

1. **API Connection Errors**
   ```bash
   # Check backend is running
   curl http://localhost:8000/api/v1/health/
   
   # Verify environment variables
   echo $NEXT_PUBLIC_API_URL
   ```

2. **Build Errors**
   ```bash
   # Clear Next.js cache
   rm -rf .next
   npm run build
   ```

3. **PDF Generation Issues**
   ```bash
   # Ensure jsPDF is installed
   npm install jspdf@^2.5.1
   ```

### Debug Mode
```bash
# Enable debug logging
NODE_ENV=development npm run dev
```

## � Integration with Backend

### Workflow Integration
1. **CV Upload**: `POST /api/v1/analysis/cv/upload`
2. **Gap Analysis**: `POST /api/v1/analysis/gap-analysis`
3. **Market Intelligence**: `POST /api/v1/analysis/market-intelligence`
4. **Results Display**: Dynamic rendering from API responses
5. **PDF Generation**: Client-side processing of API data

### Error Handling
- Network error recovery
- API timeout handling
- User-friendly error messages
- Graceful degradation

## 📄 License

MIT License - see LICENSE file for details

---

**Last Updated**: September 18, 2025
**Framework**: Next.js 14.2.32
**Node Version**: 18+
- npm or yarn

### Installation


## 🔧 Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run start` - Start production server
- `npm run lint` - Run ESLint

## 🎨 Design System

The application follows a custom design system based on the reference implementation:

### Colors
- **Primary**: #6366f1 (Indigo)
- **Secondary**: #8b5cf6 (Purple)
- **Accent**: #06b6d4 (Cyan)
- **Background**: Dark theme with multiple shades
- **Text**: Light colors with proper contrast

### Components
- **Buttons**: Primary, secondary, and icon variants
- **Cards**: Glass effect with hover animations
- **Modals**: Backdrop blur with smooth transitions
- **Progress**: Animated progress bars for workflow tracking

## 🌟 Key Features Implementation

### Multi-Agent Workflow Visualization
Real-time tracking of 4 AI agents:
1. CV Parsing & Normalization
2. Specialized Skill Analysis  
3. Market Intelligence Gathering
4. Report Generation

### Advanced Analytics
- Skill match percentage calculation
- Gap identification with priority scoring
- Market trend analysis
- Salary intelligence integration

### Career Advisory Insights
- Personalized upskilling recommendations
- Learning resource suggestions
- Interview preparation guides
- Market positioning advice

## 📱 Responsive Design

- **Mobile First**: Optimized for mobile devices
- **Tablet Support**: Enhanced layouts for tablets
- **Desktop**: Full-featured experience

## 🔗 API Integration

The frontend communicates with the Python backend through:
- RESTful API endpoints
- File upload handling
- Real-time progress updates
- Error handling and validation


### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `NEXT_PUBLIC_API_URL` | Backend API URL | `http://localhost:8000` |
| `NEXT_PUBLIC_API_TIMEOUT` | Request timeout | `30000` |
| `NEXT_PUBLIC_MAX_FILE_SIZE` | Max upload size | `10485760` (10MB) |

## 📄 License

MIT License - see LICENSE file for details
