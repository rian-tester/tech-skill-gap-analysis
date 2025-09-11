# AI-Powered Skill Gap Analyst - Frontend

A modern Next.js application that provides an intuitive interface for AI-powered skill gap analysis.

## 🚀 Features

- **Modern UI**: Built with Next.js 14 and Tailwind CSS
- **Multi-Agent Visualization**: Real-time workflow progress tracking
- **File Upload**: Drag & drop CV upload with validation
- **Interactive Results**: Comprehensive skill gap analysis with visualizations
- **Market Intelligence**: Real-time job market insights
- **Export Functionality**: Download reports in multiple formats
- **Responsive Design**: Works seamlessly across all devices

## 🛠️ Tech Stack

- **Framework**: Next.js 14 (JavaScript, no TypeScript)
- **Styling**: Tailwind CSS with custom design system
- **Icons**: React Icons + Lucide React + Font Awesome
- **Animations**: Framer Motion
- **Charts**: Recharts
- **File Handling**: React Dropzone, React PDF
- **HTTP Client**: Axios
- **Notifications**: React Hot Toast

## 📁 Project Structure

```
src/
├── app/                    # Next.js 14 App Router
│   ├── globals.css        # Global styles and CSS variables
│   ├── layout.js          # Root layout component
│   ├── page.js            # Home page
│   └── analysis/          # Analysis results pages
├── components/            # Reusable UI components
│   ├── ui/               # Basic UI components
│   ├── upload/           # File upload components
│   ├── workflow/         # Multi-agent workflow components
│   ├── results/          # Analysis results components
│   └── common/           # Common components (header, footer)
├── lib/                  # Utility functions and configurations
├── hooks/                # Custom React hooks
└── constants/            # Application constants
```

## 🚦 Getting Started

### Prerequisites

- Node.js 18.0.0 or higher
- npm or yarn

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

## 🚀 Deployment

### Development
```bash
npm run dev
```

### Production Build
```bash
npm run build
npm run start
```

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `NEXT_PUBLIC_API_URL` | Backend API URL | `http://localhost:8000` |
| `NEXT_PUBLIC_API_TIMEOUT` | Request timeout | `30000` |
| `NEXT_PUBLIC_MAX_FILE_SIZE` | Max upload size | `10485760` (10MB) |

## 📄 License

MIT License - see LICENSE file for details
