export default function UploadSection({ onStartAnalysis, backendConnected }) {
  return (
    <section className="upload-section">
      <div className="upload-card">
        <div className="upload-icon">
          <i className="fas fa-cloud-upload-alt"></i>
        </div>
        <h2>Analyze Candidate CV</h2>
        <p>Upload a CV to identify skill gaps and upskilling opportunities</p>
        
        {!backendConnected && (
          <div className="alert alert-warning">
            <i className="fas fa-exclamation-triangle"></i>
            Backend is not connected. Please check the connection.
          </div>
        )}
        
        <div className="upload-area">
          <input type="file" id="fileInput" accept=".txt,.pdf,.docx" hidden />
          <div className="upload-placeholder">
            <i className="fas fa-file-alt"></i>
            <span>Drag & drop CV here or click to browse</span>
          </div>
        </div>
        
        <div className="role-selector">
          <label htmlFor="roleSelect">Target Role:</label>
          <select id="roleSelect" className="role-select">
            <optgroup label="AI / Machine Learning">
              <option value="senior-ai-engineer">Senior AI Engineer</option>
              <option value="ml-engineer">ML Engineer</option>
              <option value="data-scientist">Data Scientist</option>
              <option value="ai-researcher">AI Researcher</option>
              <option value="llm-engineer">LLM Engineer</option>
              <option value="computer-vision-engineer">Computer Vision Engineer</option>
              <option value="nlp-engineer">NLP Engineer</option>
              <option value="mle-ops-engineer">MLOps Engineer</option>
            </optgroup>
            <optgroup label="Game Development">
              <option value="gameplay-developer">Gameplay Developer</option>
              <option value="game-ai-engineer">Game AI Engineer</option>
              <option value="technical-artist">Technical Artist</option>
              <option value="3d-graphics-programmer">3D Graphics Programmer</option>
              <option value="animator">Animator</option>
              <option value="3d-artist">3D Artist</option>
              <option value="vfx-artist">VFX Artist</option>
              <option value="game-designer">Game Designer</option>
            </optgroup>
            <optgroup label="Web Development">
              <option value="senior-frontend-developer">Senior Frontend Developer</option>
              <option value="senior-backend-developer">Senior Backend Developer</option>
              <option value="full-stack-developer">Full-Stack Developer</option>
              <option value="devops-engineer">DevOps Engineer</option>
              <option value="site-reliability-engineer">Site Reliability Engineer</option>
              <option value="cloud-architect">Cloud Architect</option>
              <option value="qa-automation-engineer">QA Automation Engineer</option>
              <option value="security-engineer">Security Engineer</option>
            </optgroup>
            <optgroup label="Robotics & IoT">
              <option value="robotics-software-engineer">Robotics Software Engineer</option>
              <option value="embedded-systems-engineer">Embedded Systems Engineer</option>
              <option value="iot-architect">IoT Solutions Architect</option>
              <option value="autonomous-systems-engineer">Autonomous Systems Engineer</option>
              <option value="control-systems-engineer">Control Systems Engineer</option>
              <option value="sensor-fusion-engineer">Sensor Fusion Engineer</option>
            </optgroup>
            <optgroup label="Generative AI & Emerging Tech">
              <option value="generative-ai-engineer">Generative AI Engineer</option>
              <option value="prompt-engineer">Prompt Engineer</option>
              <option value="ai-product-manager">AI Product Manager</option>
              <option value="stable-diffusion-artist">Stable Diffusion Artist</option>
              <option value="ai-ethics-specialist">AI Ethics Specialist</option>
              <option value="vector-database-engineer">Vector Database Engineer</option>
            </optgroup>
            <optgroup label="Data & Analytics">
              <option value="data-engineer">Data Engineer</option>
              <option value="analytics-engineer">Analytics Engineer</option>
              <option value="business-intelligence-developer">BI Developer</option>
              <option value="big-data-architect">Big Data Architect</option>
              <option value="real-time-analytics-engineer">Real-time Analytics Engineer</option>
            </optgroup>
            <optgroup label="Mobile & Cross-Platform">
              <option value="mobile-developer-ios">iOS Developer</option>
              <option value="mobile-developer-android">Android Developer</option>
              <option value="react-native-developer">React Native Developer</option>
              <option value="flutter-developer">Flutter Developer</option>
              <option value="mobile-game-developer">Mobile Game Developer</option>
            </optgroup>
            <optgroup label="Blockchain & FinTech">
              <option value="blockchain-developer">Blockchain Developer</option>
              <option value="smart-contract-developer">Smart Contract Developer</option>
              <option value="defi-protocol-engineer">DeFi Protocol Engineer</option>
              <option value="cryptography-engineer">Cryptography Engineer</option>
              <option value="fintech-backend-developer">FinTech Backend Developer</option>
            </optgroup>
          </select>
        </div>
        
        <button 
          className="btn-primary" 
          onClick={onStartAnalysis}
          disabled={!backendConnected}
        >
          <i className="fas fa-rocket"></i>
          Start Analysis
        </button>
      </div>
    </section>
  )
}
