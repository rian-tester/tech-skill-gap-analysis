/**
 * Frontend PDF Generator for Gap Analysis Reports
 * Generates PDFs from analysis data without backend dependency
 */

/**
 * Generate and download PDF report from analysis data
 * @param {Object} analysisData - Complete analysis results
 * @param {string} candidateName - Name of the candidate
 * @param {string} targetRole - Target job role
 */
export async function generateAnalysisReport(analysisData, candidateName = "Candidate", targetRole = "Target Role") {
  // Dynamic import to avoid loading jsPDF unless needed
  const { jsPDF } = await import('jspdf');
  
  const doc = new jsPDF();
  const pageWidth = doc.internal.pageSize.width;
  const margin = 20;
  const contentWidth = pageWidth - 2 * margin;
  let yPosition = 20;

  // Helper function to add text with word wrapping
  const addText = (text, fontSize = 12, isBold = false, color = [0, 0, 0]) => {
    doc.setFontSize(fontSize);
    doc.setFont("helvetica", isBold ? "bold" : "normal");
    doc.setTextColor(...color);
    
    const lines = doc.splitTextToSize(text, contentWidth);
    lines.forEach(line => {
      if (yPosition > 270) { // Check if we need a new page
        doc.addPage();
        yPosition = 20;
      }
      doc.text(line, margin, yPosition);
      yPosition += fontSize * 0.5;
    });
    yPosition += 5; // Add spacing after text
  };

  // Helper function to add section header
  const addSectionHeader = (title) => {
    yPosition += 10;
    addText(title, 16, true, [41, 128, 185]);
    yPosition += 5;
  };

  // Report Header
  addText("SKILL GAP ANALYSIS REPORT", 20, true, [52, 73, 94]);
  yPosition += 5;
  addText(`Generated on: ${new Date().toLocaleDateString()}`, 10, false, [127, 140, 141]);
  yPosition += 10;

  // Candidate Information
  addSectionHeader("📋 CANDIDATE INFORMATION");
  addText(`Name: ${candidateName}`);
  addText(`Target Role: ${targetRole}`);
  
  if (analysisData.cv_analysis?.personal_info) {
    const info = analysisData.cv_analysis.personal_info;
    if (info.email) addText(`Email: ${Array.isArray(info.email) ? info.email[0] : info.email}`);
    if (info.phone) addText(`Phone: ${Array.isArray(info.phone) ? info.phone[0] : info.phone}`);
    if (info.location) addText(`Location: ${Array.isArray(info.location) ? info.location[0] : info.location}`);
  }

  // Skills Summary
  if (analysisData.cv_analysis?.skills_extracted) {
    addSectionHeader("🔧 EXTRACTED SKILLS");
    const skillsText = `Total Skills Identified: ${analysisData.cv_analysis.skills_extracted}`;
    addText(skillsText);
    
    if (analysisData.cv_analysis.skills && analysisData.cv_analysis.skills.length > 0) {
      const skillsList = analysisData.cv_analysis.skills.join(", ");
      addText(`Skills: ${skillsList}`);
    }
  }

  // Strengths
  if (analysisData.strengths && analysisData.strengths.length > 0) {
    addSectionHeader("✅ IDENTIFIED STRENGTHS");
    analysisData.strengths.forEach((strength, index) => {
      // Handle both string and object formats
      const strengthText = typeof strength === 'string' ? strength : 
                          strength.description || strength.name || 
                          `${strength.skill_name || 'Skill'} - ${strength.level || 'Level'} (${strength.years_experience || 0} years)`;
      addText(`${index + 1}. ${strengthText}`);
    });
  }

  // Skill Gaps
  if (analysisData.skill_gaps && analysisData.skill_gaps.length > 0) {
    addSectionHeader("❌ SKILL GAPS TO ADDRESS");
    analysisData.skill_gaps.forEach((gap, index) => {
      // Handle both string and object formats
      const gapText = typeof gap === 'string' ? gap :
                     gap.description || gap.skill_name ||
                     `${gap.skill_name || 'Skill'}: ${gap.current_level || 'Current'} → ${gap.required_level || 'Required'} (${gap.gap_severity || 'Priority'})`;
      addText(`${index + 1}. ${gapText}`);
    });
  }

  // Learning Recommendations
  if (analysisData.learning_recommendations && analysisData.learning_recommendations.length > 0) {
    addSectionHeader("💡 LEARNING RECOMMENDATIONS");
    analysisData.learning_recommendations.forEach((rec, index) => {
      // Handle both string and object formats
      const recText = typeof rec === 'string' ? rec :
                     rec.description || rec.title ||
                     `${rec.skill_name || 'Course'}: ${rec.title || 'Training'} (${rec.provider || 'Provider'}, ${rec.duration || 'Duration'})`;
      addText(`${index + 1}. ${recText}`);
    });
  }

  // Market Intelligence
  if (analysisData.market_insights && analysisData.market_insights.length > 0) {
    addSectionHeader("📈 MARKET INTELLIGENCE");
    analysisData.market_insights.forEach((insight, index) => {
      // Handle both string and object formats
      const insightText = typeof insight === 'string' ? insight :
                         insight.description || insight.insight ||
                         `${insight.skill || 'Market'}: ${insight.trend || insight.summary || 'Analysis available'}`;
      addText(`${index + 1}. ${insightText}`);
    });
  }

  // Skill Demand Data
  if (analysisData.market_intelligence?.skill_demand) {
    addSectionHeader("💰 SKILL DEMAND & SALARY DATA");
    Object.entries(analysisData.market_intelligence.skill_demand).forEach(([skill, data]) => {
      if (data.salary_range) {
        addText(`${skill}: ${data.salary_range}`);
      }
      if (data.demand_level) {
        addText(`  Demand Level: ${data.demand_level}`);
      }
    });
  }

  // Geographic Demand
  if (analysisData.market_intelligence?.geographic_demand) {
    addSectionHeader("🌍 GEOGRAPHIC DEMAND");
    Object.entries(analysisData.market_intelligence.geographic_demand).forEach(([location, data]) => {
      addText(`${location}:`);
      if (data.job_count) addText(`  Job Opportunities: ${data.job_count}`);
      if (data.avg_salary) addText(`  Average Salary: ${data.avg_salary}`);
      if (data.demand_trend) addText(`  Demand Trend: ${data.demand_trend}`);
    });
  }

  // Readiness Timeline
  if (analysisData.readiness_timeline) {
    addSectionHeader("⏰ CAREER READINESS TIMELINE");
    addText(analysisData.readiness_timeline);
  }

  // Execution Summary
  if (analysisData.execution_summary) {
    addSectionHeader("⚡ PROCESSING SUMMARY");
    const summary = analysisData.execution_summary;
    if (summary.step1_cv_parsing_time) addText(`CV Parsing: ${summary.step1_cv_parsing_time}ms`);
    if (summary.step2_skill_analysis_time) addText(`Skill Analysis: ${summary.step2_skill_analysis_time}ms`);
    if (summary.step3_market_intelligence_time) addText(`Market Intelligence: ${summary.step3_market_intelligence_time}ms`);
    if (summary.step4_gap_analysis_time) addText(`Gap Analysis: ${summary.step4_gap_analysis_time}ms`);
    if (summary.total_time) addText(`Total Processing Time: ${summary.total_time}ms`);
  }

  // Footer
  yPosition += 20;
  addText("Report generated by AI Skill Gap Analyst", 8, false, [127, 140, 141]);
  
  // Generate filename with timestamp
  const timestamp = new Date().toISOString().slice(0, 19).replace(/:/g, '-');
  const filename = `Gap_Analysis_Report_${candidateName.replace(/\s+/g, '_')}_${timestamp}.pdf`;
  
  // Download the PDF
  doc.save(filename);
  
  return filename;
}

/**
 * Generate a simplified summary PDF
 * @param {Object} analysisData - Analysis results
 * @param {string} candidateName - Candidate name
 */
export async function generateQuickSummary(analysisData, candidateName = "Candidate") {
  const { jsPDF } = await import('jspdf');
  const doc = new jsPDF();
  
  let y = 30;
  
  // Title
  doc.setFontSize(18);
  doc.setFont("helvetica", "bold");
  doc.text("QUICK SKILL GAP SUMMARY", 20, y);
  y += 20;
  
  // Candidate
  doc.setFontSize(12);
  doc.setFont("helvetica", "normal");
  doc.text(`Candidate: ${candidateName}`, 20, y);
  y += 10;
  doc.text(`Date: ${new Date().toLocaleDateString()}`, 20, y);
  y += 20;
  
  // Key Metrics
  const skillsCount = analysisData.cv_analysis?.skills_extracted || 0;
  const strengthsCount = analysisData.strengths?.length || 0;
  const gapsCount = analysisData.skill_gaps?.length || 0;
  const recommendationsCount = analysisData.learning_recommendations?.length || 0;
  
  doc.setFont("helvetica", "bold");
  doc.text("KEY METRICS:", 20, y);
  y += 10;
  
  doc.setFont("helvetica", "normal");
  doc.text(`• Skills Extracted: ${skillsCount}`, 25, y); y += 8;
  doc.text(`• Strengths Identified: ${strengthsCount}`, 25, y); y += 8;
  doc.text(`• Skill Gaps Found: ${gapsCount}`, 25, y); y += 8;
  doc.text(`• Recommendations: ${recommendationsCount}`, 25, y); y += 15;
  
  // Top 3 Strengths
  if (analysisData.strengths && analysisData.strengths.length > 0) {
    doc.setFont("helvetica", "bold");
    doc.text("TOP STRENGTHS:", 20, y);
    y += 10;
    
    doc.setFont("helvetica", "normal");
    analysisData.strengths.slice(0, 3).forEach((strength, index) => {
      // Handle both string and object formats
      const strengthText = typeof strength === 'string' ? strength : 
                          strength.description || strength.name || 
                          `${strength.skill_name || 'Skill'} - ${strength.level || 'Level'} (${strength.years_experience || 0} years)`;
      const lines = doc.splitTextToSize(`${index + 1}. ${strengthText}`, 160);
      lines.forEach(line => {
        doc.text(line, 25, y);
        y += 8;
      });
    });
    y += 10;
  }
  
  // Top 3 Gaps
  if (analysisData.skill_gaps && analysisData.skill_gaps.length > 0) {
    doc.setFont("helvetica", "bold");
    doc.text("CRITICAL GAPS:", 20, y);
    y += 10;
    
    doc.setFont("helvetica", "normal");
    analysisData.skill_gaps.slice(0, 3).forEach((gap, index) => {
      // Handle both string and object formats
      const gapText = typeof gap === 'string' ? gap :
                     gap.description || gap.skill_name ||
                     `${gap.skill_name || 'Skill'}: ${gap.current_level || 'Current'} → ${gap.required_level || 'Required'}`;
      const lines = doc.splitTextToSize(`${index + 1}. ${gapText}`, 160);
      lines.forEach(line => {
        doc.text(line, 25, y);
        y += 8;
      });
    });
  }
  
  const filename = `Quick_Summary_${candidateName.replace(/\s+/g, '_')}_${Date.now()}.pdf`;
  doc.save(filename);
  return filename;
}

export default { generateAnalysisReport, generateQuickSummary };