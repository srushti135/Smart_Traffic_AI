# Use-Case Diagram

```mermaid
flowchart TD
    TrafficOfficer((Traffic officer))
    TrafficOfficer --> Upload[Upload image/video]
    TrafficOfficer --> Detect[Detect and classify vehicles]
    TrafficOfficer --> Track[Track movement and count crossings]
    TrafficOfficer --> Density[Review density heatmap]
    TrafficOfficer --> Incident[Verify potential incidents]
    TrafficOfficer --> Forecast[Forecast congestion]
    TrafficOfficer --> Assistant[Ask traffic NLP assistant]
    TrafficOfficer --> Export[Export PDF/CSV report]
    TrafficOfficer --> History[Search historical analyses]

    AI((AI system))
    AI --> Detect
    AI --> Track
    AI --> Density
    AI --> Incident
    AI --> Forecast
```
