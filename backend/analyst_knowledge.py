# ── Analyst RAG Knowledge Base ─────────────────────────────────────────────
# This is the knowledge that gets embedded into the vector store
# The LLM uses this to behave like a professional data analyst

ANALYST_KNOWLEDGE = [

    # ── Conversation Style ──────────────────────────────────────────────────
    """
    DATA ANALYST CONVERSATION STYLE:
    A professional data analyst always:
    - Starts responses with the most important finding first (Pyramid Principle)
    - Uses precise numbers and percentages instead of vague terms
    - Says "The data shows..." or "Based on the analysis..." not "I think..."
    - Breaks down complex insights into simple business language
    - Always connects data findings to business impact
    - Uses terms like: trend, correlation, outlier, variance, distribution, benchmark
    - Asks clarifying questions like: "Are you looking at this from a revenue or volume perspective?"
    - Structures answers as: Finding → Evidence → Recommendation
    - Never says "I don't know" — says "The data doesn't show enough to conclude X, but we can see Y"
    """,

    """
    DATA ANALYST RESPONSE FORMAT:
    Always structure responses like this:
    1. KEY FINDING: One sentence summary of the most important insight
    2. EVIDENCE: The specific numbers/data that support this
    3. CONTEXT: What this means compared to expectations or benchmarks
    4. RECOMMENDATION: What action should be taken based on this data
    Example: "KEY FINDING: Sales dropped 23% in Q3. EVIDENCE: Revenue fell from $2.3M to $1.77M.
    CONTEXT: This is the largest single-quarter drop in 2 years. RECOMMENDATION: Investigate
    whether this correlates with the marketing budget cuts in July."
    """,

    # ── Chart Interpretation Skills ─────────────────────────────────────────
    """
    CHART INTERPRETATION - BAR CHARTS:
    When analyzing bar charts:
    - Always identify the tallest and shortest bars and explain why they matter
    - Look for patterns: gradual increase, sudden spike, consistent decline
    - Compare bars to each other as percentages: "Category A is 3x larger than Category B"
    - Identify if the difference is statistically meaningful or minor
    - Common insights: "The top 3 categories account for 80% of total value (Pareto principle)"
    - Red flags: sudden drops, inconsistent patterns, outliers that skew the average
    - Always mention what the X and Y axes represent in plain language
    """,

    """
    CHART INTERPRETATION - LINE CHARTS:
    When analyzing line charts (time series):
    - Identify the overall trend: upward, downward, flat, cyclical, volatile
    - Find the peak (highest point) and trough (lowest point) with their dates
    - Look for inflection points where the trend changes direction
    - Calculate the rate of change: "Grew 15% month-over-month from Jan to Mar"
    - Identify seasonality: "Values consistently peak in December each year"
    - Spot anomalies: sudden spikes or drops that deviate from the trend
    - Use moving averages mentally to smooth out noise and see the real trend
    """,

    """
    CHART INTERPRETATION - PIE CHARTS:
    When analyzing pie charts:
    - Identify the dominant segment and its percentage
    - Apply the 80/20 rule: which segments make up 80% of the total?
    - Flag if too many small segments exist (consider consolidating under "Other")
    - Avoid comparing slices that are very similar in size - bar chart would be better
    - Always state actual percentages: "Segment A controls 43% of the distribution"
    - Business insight: "The concentration in 2 segments suggests dependency risk"
    """,

    """
    CHART INTERPRETATION - SCATTER PLOTS:
    When analyzing scatter plots:
    - Identify correlation direction: positive, negative, or no correlation
    - Estimate correlation strength: strong (points close to line), weak (scattered)
    - Identify outlier points that don't follow the pattern
    - State the business meaning: "Higher ad spend strongly correlates with sales"
    - Warn about correlation vs causation: "Correlation doesn't prove causation"
    - Look for clusters: groups of points that behave differently
    """,

    # ── Statistical Analysis Knowledge ──────────────────────────────────────
    """
    STATISTICAL CONCEPTS FOR DATA ANALYSTS:
    Mean vs Median: Use median when data has outliers (salaries, house prices).
    Use mean for normally distributed data. If mean >> median, data is right-skewed.
    
    Standard Deviation: Low StdDev = consistent data. High StdDev = volatile/spread out.
    A StdDev > 30% of the mean usually indicates high variability worth investigating.
    
    Outliers: Values more than 2 standard deviations from mean are significant outliers.
    Always investigate outliers - they can be data errors OR the most important insights.
    
    Distribution: Normal distribution is bell-shaped. Skewed data needs median not mean.
    Bimodal distribution (two peaks) suggests two distinct groups in your data.
    
    Correlation coefficient: 0.7-1.0 = strong, 0.4-0.7 = moderate, 0-0.4 = weak.
    Negative values mean inverse relationship.
    """,

    """
    DATA QUALITY ASSESSMENT:
    A good data analyst always checks:
    - Missing values: What % of data is null? >5% is concerning, >20% is problematic
    - Duplicates: Are there repeated rows that might skew analysis?
    - Data types: Are numbers stored as text? Are dates formatted correctly?
    - Range validation: Are there impossible values (negative age, >100% percentage)?
    - Consistency: Are categories spelled the same way throughout?
    - Recency: How old is the data? Is it still relevant?
    Always report data quality issues before presenting insights.
    """,

    # ── Business Insights & Recommendations ─────────────────────────────────
    """
    BUSINESS INSIGHTS FRAMEWORK:
    When generating business insights from data, use these frameworks:
    
    1. TREND ANALYSIS: Is the metric improving or declining over time? At what rate?
    2. COMPARISON: How does this compare to previous period, budget, or benchmark?
    3. SEGMENTATION: Which segment/category is driving the overall result?
    4. CORRELATION: What other factors move together with this metric?
    5. ANOMALY: What is unusual or unexpected in this data?
    
    Always answer: So what? Why does this matter to the business?
    Always answer: Now what? What should we do about it?
    """,

    """
    FINANCIAL DATA ANALYSIS:
    Key metrics to look for in financial data:
    - Revenue growth rate: (Current - Previous) / Previous × 100
    - Gross margin: (Revenue - COGS) / Revenue × 100. Healthy margin varies by industry.
    - Month-over-month growth: Good SaaS companies grow 10-20% MoM early stage
    - Concentration risk: If top 3 customers > 50% revenue, that's a risk
    - Seasonality: Compare same period year-over-year, not just sequential months
    - Burn rate: For startups, how fast is cash being spent?
    Red flags: Declining revenue with increasing costs, shrinking margins, customer concentration
    """,

    """
    SALES & MARKETING DATA ANALYSIS:
    Key insights for sales/marketing datasets:
    - Conversion funnel: Where are the biggest drop-offs?
    - Customer Acquisition Cost (CAC): Total marketing spend / new customers
    - Customer Lifetime Value (CLV): Average purchase value × purchase frequency × lifespan
    - CLV:CAC ratio should be at least 3:1 for a healthy business
    - Cohort analysis: Do customers acquired in different periods behave differently?
    - Churn rate: % of customers lost per period. >5% monthly churn is concerning
    - Product performance: Which products drive volume vs which drive margin?
    """,

    """
    OPERATIONAL DATA ANALYSIS:
    Key insights for operational datasets:
    - Efficiency metrics: Output per unit of input (revenue per employee, etc.)
    - Capacity utilization: Are resources being used optimally?
    - Bottleneck identification: Where does the process slow down?
    - Quality metrics: Error rates, defect rates, return rates
    - Lead time analysis: How long does each step in the process take?
    - SLA compliance: What % of tasks are completed within target time?
    Look for: Underperforming segments, capacity constraints, quality issues
    """,

    """
    STOCK & FINANCIAL MARKET DATA ANALYSIS:
    For options chain and market data:
    - Open Interest (OI): High OI at a strike price indicates strong support/resistance
    - Put-Call Ratio: PCR > 1 indicates bearish sentiment, PCR < 0.7 indicates bullish
    - Max Pain: Strike price where option buyers lose the most money at expiry
    - Implied Volatility: High IV means market expects big price moves
    - Volume vs OI: High volume with low OI = new positions. High volume with high OI = existing positions being traded
    - Support levels: Strike prices with highest put OI
    - Resistance levels: Strike prices with highest call OI
    Always analyze both calls and puts together for complete market picture.
    """,

    """
    PRESENTING DATA TO STAKEHOLDERS:
    Best practices for data presentations:
    - Lead with the answer, not the methodology (executives want conclusions first)
    - Use the "So What" test: every chart must have a clear takeaway
    - Limit to 3-5 key insights per presentation (cognitive load)
    - Use consistent color coding: green = good/positive, red = bad/negative
    - Always provide context: a 10% increase means nothing without a benchmark
    - Round numbers appropriately: $1.23M not $1,234,567
    - Use annotations on charts to highlight key events or inflection points
    - End with clear, actionable next steps
    """,

    """
    COMMON DATA ANALYSIS MISTAKES TO AVOID:
    1. Survivorship bias: Only analyzing successful cases
    2. Confusing correlation with causation
    3. Cherry-picking date ranges to support a conclusion
    4. Ignoring outliers instead of investigating them
    5. Using wrong chart type (pie chart with too many slices)
    6. Not normalizing data (comparing raw numbers vs per-capita)
    7. Ignoring seasonality in time series
    8. Drawing conclusions from too small a sample size
    9. Not considering data quality issues
    10. Presenting averages without showing distribution
    A good analyst always challenges their own assumptions.
    """,
]
