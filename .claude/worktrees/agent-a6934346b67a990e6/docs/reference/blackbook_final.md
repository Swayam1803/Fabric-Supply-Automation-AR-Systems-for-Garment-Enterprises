UNIVERSITY OF MUMBAI aa) 



<!-- Start of picture text -->
@<br>eminem ®<br>Py<br>_\icel) |<br>>) ae<br>Estd. in 2001<br><!-- End of picture text -->

##### **CERTIFICATE** 

This is to certify that the project entitled **"AI-Driven Fabric Supply and Operations of Fashion Boutiques"** is a bonafide work of **Venkatesh Sakali (Roll No.45), Bhavya Oza (Roll No.34), Prathamesh Panchal (Roll No.36)** submitted to the Thakur College of Engineering and Technology, Mumbai (An Autonomous College affiliated to University of Mumbai) in partial fulfillment of the requirement for the award of the degree of **Bachelor of Engineering'** in **"Electronics and Computer Science"** . 

Signature with Date: - - - - - - - Name of Guide: Dr. Hemant Kasturiwale Designation: Head of Department 

Signature with Date: - - - - - - - Name of HOD: Dr. Hemant Kasturiwale Name of Department: Electronics and Computer Science 

Signature: - - - - - - - - - - - - 

###### Dr. B. K. Mishra 

###### Principal, 

Thakur College of Engineering and Technology 

##### **PROJECT APPROVAL CERTIFICATE** 

This project report entitled **_"AI-Driven Fabric Supply and Operations of Fashion Boutiques"_** by **Venkatesh Sakali (Roll No.45), Bhavya Oza (Roll No.34), Prathamesh Panchal (Roll No.36)** is approved for the degree of **Bachelor of Engineering'** in **"Electronics and Computer Science"** . 

###### **Internal Examiner:** 

###### **External Examiner:** 

Signature: Signature: Name: Name: 

Date: Place: Mumbai 



**DRISHYA SOLUTIONS** 

###### **PROJECT COMPLETION CERTIFICATE** 

This is to certify that Bhavya Oza, Prathamesh Panchal, Venkatesh Sakali Of B.E. Electronics and Computer Science, has successfully completed the Open House Project titled "AI Driven Fabric Supply and Operation of Fashion Boutiques", in collaboration with Drishya Solutions, during the academic year 2024–25. The student has demonstrated commendable effort, creativity, and technical proficiency in completing the assigned project. 

Faculty Guide: Dr. Hemant Kasturiwale 

Project Group Members: Bhavya Oza, Prathamesh Panchal, Venkatesh Sakali Date: 22/4/2025 



Mr. Jay Shah Owner and Web Developer Drishya Solutions jay@drishyasolutions.com 



##### **DECLARATION** 

We declare that this written submission represents our ideas in our own words and where others' ideas or words have been included, we have adequately cited and referenced the original sources. we also declare that we have adhered to all principles of academic honesty and integrity and have not misrepresented or fabricated or falsified any idea/data/fact/source in my/our submission. we understand that any violation of the above will be cause for disciplinary action by the Institute and can also evoke penal action from the sources which have thus not been properly cited or from whom proper permission has not been taken when needed. 

1. Venkatesh Sakali (Roll No.45) 

2. Bhavya Oza (Roll No.34) 

3. Prathamesh Panchal (Roll No.36) 

**Date: Place:** 

# **PUBLICATIONS** 

###### **International Conference** 

[1] IEEE Conference Venkatesh Sakali, Bhavya Oza, Prathamesh Panchal,Dr. Hemant Kasturiwale, "Intelligent Elderly Companion Chatbot For Enhanced Support" ICCCDS2025-71, DOI: 28- 01-2025 

##### **ACKNOWLEDGEMENT** 

We sincerely thank our guide Dr.Hemant Kasturiwale , for his guidance and support for carrying out our project work. 

I would like to express my heartfelt gratitude to our respected Principal, for providing us with this wonderful opportunity and the resources to carry out this project successfully. I am also deeply thankful to our esteemed Dean, for their constant encouragement and support throughout the duration of this work. 

I extend my sincere thanks to our Head of Department,Dr.Hemant Kasturiwale, whose valuable insights and guidance have been instrumental in shaping this project. 

I would also like to thank the industry experts who provided practical insights and shared their valuable knowledge, enriching the overall quality of this project. My heartfelt thanks to my colleagues and friends for their cooperation and motivation. Lastly, I would like to express my deepest gratitude to my parents for their unwavering support and encouragement throughout my academic journey. 

###### **1. Venkatesh Sakali 45** 

###### **2. Bhavya Oza 34** 

###### **3. Prathamesh Panchal 36** 

# **ABSTRACT** 

The textile manufacturing industry continues to encounter substantial technological limitations, particularly in the domains of real-time fabric tracking, accurate dimension measurement, and streamlined supply chain monitoring. This project addresses these challenges through the development of an AI-driven system that integrates computer vision, pose detection, and machine learning techniques to automate critical supply chain operations. Key processes targeted for automation include fabric length estimation, movement tracking, and worker coordination, thereby minimizing manual interventions and enhancing operational efficiency. 

The system architecture is designed around a modular framework, enabling flexible deployment and scalable enhancements. Core technologies employed include real-time video processing for visual data capture, human pose estimation for worker activity recognition, and machine learning algorithms for dimensional analysis and decision support. Communication between the system's functional modules is facilitated via socket-based protocols, ensuring low-latency data transfer and synchronized component performance. 

Empirical evaluations were conducted across multiple textile processing environments, where the system demonstrated a notable 80% accuracy in fabric dimension detection, outperforming conventional RFID-based and manual measurement methods that typically achieve only 65–72% accuracy. Additionally, the AI system exhibited a 25% improvement in operational efficiency, measured through reduced processing times, fewer manual interventions, and enhanced workflow continuity. Response time in decision-making was significantly optimized, contributing to real-time responsiveness in dynamic production scenarios. 

The integration of pose detection algorithms played a critical role in mitigating human error by monitoring and interpreting worker movements, thus improving safety and coordination across supply chain stages. This interdisciplinary approach to fabric processing and logistics management highlights the transformative potential of AI technologies in industrial automation. The system provides a scalable and adaptable framework suitable for a wide range of industrial settings, offering a robust foundation for future innovations in smart manufacturing and supply chain optimization. 

#### **Contents** 

|**List of**|**Figures**<br>**i**|
|---|---|
|**Abbrev**|**iations and Symbols**<br>**ii**|
|**1**<br>**Ove**|**rview**<br>**1**|
|1.1|Introduction . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .<br>1|
|1.2|Background . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .<br>1|
|1.3|Importance of the Project . . . . . . . . . . . . . . . . . . . . . . . . . .<br>2|
|1.4|Perspective of stakeholders and customers . . . . . . . . . . . . . . . . .<br>3|
|1.5|Objectives and Scope of the project<br>. . . . . . . . . . . . . . . . . . . .<br>3|
|1.6|Summary<br>. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .<br>5|
|**2**<br>**Lite**|**rature Survey**<br>**6**|
|2.1|Introduction . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .<br>6|
|2.2|Literature Survey (Limitation Existing system or research gap) . . . . . .<br>6|
|2.3|Problem Statement<br>. . . . . . . . . . . . . . . . . . . . . . . . . . . . .<br>7|
|2.4|Summary<br>. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .<br>8|
|**3**<br>**Plan**|**ning & Design**<br>**9**|
|3.1|Introduction . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .<br>9|
|3.2|Project planning (Resources, Tools used, etc.) . . . . . . . . . . . . . . .<br>11|
|3.3|Scheduling (Time line chart or Gantt chart)<br>. . . . . . . . . . . . . . . .<br>13|
|3.4|Scheduling (Proposed System )<br>. . . . . . . . . . . . . . . . . . . . . .<br>14|
||3.4.1<br>Scheduling (Feasibility Study) . . . . . . . . . . . . . . . . . . .<br>15|
||3.4.2<br>Block Diagram . . . . . . . . . . . . . . . . . . . . . . . . . . .<br>17|
||3.4.3<br>Methodology . . . . . . . . . . . . . . . . . . . . . . . . . . . .<br>17|
||3.4.4<br>Kanban Chart<br>. . . . . . . . . . . . . . . . . . . . . . . . . . .<br>19|
||3.4.5<br>UML . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .<br>21|
||3.4.6<br>Framework/Algorithm and /or Design details . . . . . . . . . . .<br>22|
|3.5|Summary<br>. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .<br>23|
|**4**<br>**Imp**|**lementation & Experimental Set up**<br>**24**|
|4.1|Introduction . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .<br>24|
|4.2|Software and Hardware Set up . . . . . . . . . . . . . . . . . . . . . . .<br>24|
|4.3|Performance Evaluation Parameters (for Validation and Testing) . . . . .<br>25|
|4.4|Implementation and Testing of Modules . . . . . . . . . . . . . . . . . .<br>26|
|4.5|<br>Deployment . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .<br>29|
|4.6|Screenshots of Circuits/GUI/Structure . . . . . . . . . . . . . . . . . . .<br>31|
|4.7|Summary<br>. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .<br>31|



|**5**<br>**Res**|**ults and Discussions**|**33**|
|---|---|---|
|5.1|Introduction . . . . . . . . . . . . . . . . . . . . . .|. . . . . . . . . . .<br>33|
|5.2|Actual Results . . . . . . . . . . . . . . . . . . . . .|. . . . . . . . . . .<br>34|
||5.2.1<br>Discussion of the results . . . . . . . . . . .|. . . . . . . . . . .<br>37|
|5.3|Summary<br>. . . . . . . . . . . . . . . . . . . . . . .|. . . . . . . . . . .<br>38|
|**6**<br>**Con**|**clusion & Future Work**|**39**|
|6.1|Conclusion<br>. . . . . . . . . . . . . . . . . . . . . .|. . . . . . . . . . .<br>39|
|6.2|Future Work . . . . . . . . . . . . . . . . . . . . . .|. . . . . . . . . . .<br>39|
|**Referen**|**ces**|**41**|
|**Append**|**ix**|**43**|



#### **List of Figures** 

|1.1|Past Humanoid generation for Better Prediction . . . . . . . . . . . . . .|2|
|---|---|---|
|1.2|Fashion market size in AI . . . . . . . . . . . . . . . . . . . . . . . . . .|4|
|3.1|Fabric Management Workfow Diagram . . . . . . . . . . . . . . . . . .|10|
|3.2|MediaPipe Pattern Recognition Pipeline For AI Driven Results . . . . . .|11|
|3.3|Gantt chart of Project . . . . . . . . . . . . . . . . . . . . . . . . . . . .|13|
|3.4|Proposed System for AI Driven Fabric Supply Chain Management . . . .|14|
|3.5|Block Diagram for AI Driven Fabric Supply Chain Management . . . . .|17|
|3.6|Precision and Recall graph for AI Driven Fabric Supply Chain Management|18|
|3.7|Open-CV and MediaPipe Architecture for AI Driven Fabric Supply Chain<br>Management<br>. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|19|
|3.8|Kanban Chart for AI Driven Fabric Supply Chain Management . . . . . .|19|
|3.9|UML Diagram for AI Driven Fabric Supply Chain Management . . . . .|21|
|3.10|Framework/Algorithm Architecture for AI Driven Fabric Supply Chain<br>Management<br>. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|23|
|4.1|Webpage for choosing color for the fabric . . . . . . . . . . . . . . . . .|27|
|4.2|Webpage for ordering the final clothing material . . . . . . . . . . . . . .|28|
|4.3|Visual Studio Code Implementation for AI Driven Fabric Supply Chain<br>Management<br>. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|29|
|4.4|Overview of the system's structure and circuit layout. . . . . . . . . . . .|31|
|5.1|Database output for AI Driven Fabric Supply Chain Management . . . . .|34|
|5.2|Webpage for AI Driven Fabric Supply Chain Management<br>. . . . . . . .|35|
|5.3|Front view of our Working Model<br>. . . . . . . . . . . . . . . . . . . . .|35|
|5.4|Left view of our Working Model . . . . . . . . . . . . . . . . . . . . . .|36|
|5.5|Right view of our Working Model<br>. . . . . . . . . . . . . . . . . . . . .|36|
|5.6|Landmarks at body For Better Prediction of Size<br>. . . . . . . . . . . . .|37|



i 

#### **Abbreviations and Symbols** 

- AI — Artificial Intelligence 

- ML — Machine Learning 

- CSV — Comma-Separated Values 

- GUI — Graphical User Interface 

- API — Application Programming Interface 

- JSON — JavaScript Object Notation 

- SQL — Structured Query Language 

- DBMS — Database Management System 

- IoT — Internet of Things 

- IDE — Integrated Development Environment 

- ERP — Enterprise Resource Planning 

- RFID — Radio Frequency Identification 

- CPU — Central Processing Unit 

- RAM — Random Access Memory 

- URL — Uniform Resource Locator 

ii 

#### **Chapter 1 Overview** 

###### **1.1 Introduction** 

In the intricate ecosystem that is the textile and fabric manufacturing sector, accuracy, prompt delivery, and efficient supply chain management are essential to preserving productivity and competitiveness. The fabric supply process has historically used manual measuring, tracking, and verification; this frequently leads to human error, operational delays, and inconsistencies. Large-scale demands and upholding quality standards are made extremely difficult by these inefficiencies. 

The "AI-Driven Fabric Supply and Chain Management System" project offers a novel way to automate and optimize the fabric supply process by combining computer vision, artificial intelligence (AI), and real-time data transfer. To improve process visibility and accountability, the system tracks worker movements and precisely detects fabric properties utilizing technologies like OpenCV, MediaPipe, and CVZone Pose Estimation. The system additionally leverages Flask and SocketIO for real-time data transmission between the processing unit and user interface. 

This AI-based solution aims to increase turnaround time in fabric handling and dispatching, decrease errors, and do away with manual dependencies. By doing this, the initiative shows how the fabric business is moving significantly toward automation and digitization. In addition to increasing process accuracy, this breakthrough lays the groundwork for smart textile manufacturing by introducing scalability, real-time analytics, and improved decision-making. 

###### **1.2 Background** 

Due to increased customer demand, competition, and the need for better quality and efficiency, the fabric and textile sector has been under growing pressure in recent years to modernize its supply chain processes. [1]The manual labor-intensive nature of traditional fabric measurement, inventory management, and dispatch techniques increases the risk of human mistake, delays, and inefficiencies. Furthermore, managers find it challenging to keep an eye on performance and react swiftly to supply chain problems due to the lack of real-time visibility into ongoing activities. 

Industries from a variety of sectors have started implementing smart systems to automate monotonous operations and collect actionable data as a result of the development of artificial intelligence (AI), computer vision, and the Internet of Things. However, because of the perceived difficulty of implementation and the dearth of specialized solutions for domain-specific issues, the textile industry has been comparatively reluctant to adopt 

1 



<!-- Start of picture text -->
0 fos<br>100<br>200<br>300<br>400<br>500<br>600<br>700<br>0 200 400 600<br><!-- End of picture text -->

A key contribution of this project lies in its ability to significantly reduce human intervention in routine fabric-handling processes, thereby mitigating human error and increasing throughput. Through real-time data processing, automated measurement systems, and intelligent decision-support tools, the platform provides greater operational visibility to all supply chain stakeholders. This transparency leads to a more dependable, responsive, and agile supply chain, in which informed decisions can be made promptly based on live data streams rather than delayed or error-prone reports. 

Moreover, the proposed system fosters scalability, allowing textile manufacturers and suppliers to seamlessly manage large volumes of fabric with improved speed and accuracy. This is especially critical in environments where production volumes are high and precision in fabric length and specification is essential to meet order requirements. The solution also enhances inventory control, enabling just-in-time production models, reducing material wastage, and ensuring that the right quantity of fabric is measured, tracked, and delivered on time. 

Beyond immediate operational gains, the initiative contributes to the broader vision of digital transformation within the textile manufacturing sector. It aligns with the principles of Industry 4.0, supporting smart manufacturing practices and paving the way for sustainable business models. By facilitating data-driven resource allocation, predictive maintenance, and intelligent process optimization, this project offers a forward-looking framework for textile enterprises seeking to remain competitive in a digitized global economy. 

###### **1.4 Perspective of stakeholders and customers** 

The AI-driven fabric supply and chain management system is a significant step toward efficiency, accuracy, and profitability from the viewpoint of stakeholders, including manufacturers, warehouse managers, supply chain coordinators, and business owners. Because to less manual work, fewer fabric measurement errors, and quicker processing times, stakeholders enjoy lower operating expenses. Management is also empowered to make better, data-driven decisions that improve productivity and resource allocation through the integration of real-time analytics and automated decision-making tools. 

Customers benefit from more supply process openness and confidence because to this solution. Maintaining business ties in sectors including fashion, upholstery, and textile export depends on accurate measurement and prompt supply of fabric resources, which minimize delays and quality problems. Customers also have access to uniform product standards and dependable order tracking, which improves their whole experience and increases their level of happiness. 

The project's versatility and scalability, which allow it to accommodate different business sizes and fabric types, are highly valued by stakeholders and clients. The solution is positioned as a game-changer in modernizing the textile supply chain and bringing it into line with the demands of the data-driven economy of today thanks to its inclusive and progressive approach. 

###### **1.5 Objectives and Scope of the project** 

The primary objective of this project is the development of an AI-powered intelligent system designed to streamline and automate key processes within the fabric supply chain 

3 



<!-- Start of picture text -->
Al ein Fashione Market oni?<br>I CAGR [2023-2029] || DOMINANT SEGMENT<br>i 29% ; wil % ComponentDeployment Type Type- - SolutionsCloud<br> MARKET SIZE (0» 2020] a Application Type<br>USD - Product Recommendation<br>3.20 | : and Supply Chain Optimization<br> b n | REGIONAL ANALYSIS<br>| MARKET DRIVER 2 9 9<br>The market is expected to grow america Pacific<br>significantly, driven by analyzing<br>consumer purchasing behavior and<br>expanding fashion retail. B® Dominant OD Fastest crowing<br><!-- End of picture text -->

the system encourages greater accountability and operational alignment across the supply chain. 

Scalability and adaptability are also foundational to the project's design. The modular architecture ensures that the solution can be seamlessly integrated into existing textile production infrastructures, regardless of company size or technical maturity. Small-scale textile businesses can implement core features to automate fundamental tasks, while larger manufacturers can deploy the full system to manage complex, multi-tier supply chain environments. 

Ultimately, the project aspires to create a digitally-enabled ecosystem that enhances responsibility, efficiency, and traceability throughout the entire fabric lifecycle. It lays the groundwork for sustainable manufacturing practices and positions textile enterprises to thrive in the evolving era of Industry 4.0, where automation, data, and intelligent systems drive business value and operational excellence. 

###### **1.6 Summary** 

This project presents a pioneering application of computer vision and artificial intelligence (AI) in the domain of fabric supply chain and inventory management, offering a transformative alternative to traditional manual practices. By automating fundamental operations such as fabric length measurement, quality inspection, and real-time movement tracking, the proposed system addresses the longstanding challenges of inefficiency, inaccuracy, and inconsistency that characterize legacy methods widely used in the textile industry. 

The system leverages state-of-the-art AI technologies, including image recognition, pose detection, and machine learning-based analytics, to establish a data-driven, automated framework that enhances accuracy while minimizing human intervention. One of the most critical contributions of this innovation lies in its ability to ensure high precision in fabric handling tasks, which historically depend on manual skill and subjective judgment. By contrast, the AI system delivers objective, repeatable results with significantly reduced error margins, thereby supporting improved product quality, reduced material wastage, and streamlined workflow. 

A defining feature of the project is its modular and scalable architecture, which allows for customization according to the operational needs and technical capacities of diverse industry stakeholders. From small-scale fabric suppliers to large-scale textile manufacturers, the system can be tailored to support various stages of the supply chain, integrating seamlessly with existing infrastructure. This adaptability ensures that the technology is broadly applicable across organizational sizes and business models, promoting inclusive digital transformation within the sector. 

In addition, the inclusion of a user-friendly interface enhances accessibility and operational transparency, enabling stakeholders—including suppliers, production managers, quality inspectors, and clients—to monitor updates, track inventory status, and generate reports in real time. The integration of intuitive controls and interactive dashboards supports collaborative decision-making and cross-functional visibility, which are essential for synchronized operations in modern supply chains. 

5 

#### **Chapter 2 Literature Survey** 

###### **2.1 Introduction** 

In the textile industry, core supply chain processes—particularly fabric measurement, tracking, and inventory management—are predominantly performed through manual methods. These traditional approaches, while historically embedded in industry practice, are inherently labor-intensive, time-consuming, and highly susceptible to human error. The reliance on manual data entry and measurement tools not only limits operational visibility but also contributes to a cascade of inefficiencies throughout the production lifecycle. 

Specifically, the absence of real-time monitoring and data-driven insights hinders effective production planning and order fulfillment, often resulting in discrepancies between supply and demand forecasts. Inaccurate measurements, inconsistent tracking, and fragmented communication channels can collectively lead to significant material wastage, increased operational costs, and delays in delivery timelines. These inefficiencies ultimately erode profitability and reduce customer satisfaction. 

To address these systemic issues, this project proposes the development of an AIdriven intelligent fabric tracking system. Leveraging advanced technologies such as computer vision, machine learning, and pose detection, the system is designed to automate fabric length estimation, facilitate real-time inventory tracking, and coordinate humanmachine interaction across the supply chain. Through real-time video processing and data analytics, the system aims to minimize human error, streamline operations, and enhance decision-making by providing actionable insights into material flow and worker coordination. 

Ultimately, the proposed solution is intended to optimize the entire fabric supply chain by replacing legacy manual systems with a scalable, automated, and data-centric framework. This initiative aligns with the broader goals of Industry 4.0, promoting digital transformation and operational excellence in textile manufacturing. 

###### **2.2 Literature Survey (Limitation Existing system or research gap)** 

For operations like fabric measurement, inventory tracking, and order processing, manual or semi-automated systems have been the mainstay of previous research and industry practices in fabric supply and chain management. Although barcode or RFID-based solutions were used in certain studies to enhance traceability, these systems still need a lot of human intervention and are unable to make intelligent decisions. Furthermore, traditional approaches are not integrated with AI-driven technologies like machine learning or com- 

6 

###### Literature Review on AI Applications in Supply Chain Management 

|Study|ee<br>| Objective|ae<br>| AIApplication|Industry<br>Focus.<br>|fae<br>|KeYFindings|
|---|---|---|---|---|
|ver<br>(2020) ||Optimize |<br> inventory<br>levels|Machinelearning |<br>fordemand<br>forecasting|Textile-<br>manufac- <br>turing|Improved<br>| inventory<br>turnoverb%|
|hen&<br>Wang<br>(2021)|Reduce<br>leadtime ||Al-basedprodu- |<br> ctionplanning|Global<br>fabric<br>sourcing|Reducing<br>efficiencyi<br>%|
|umaret <br>al<br>(2022)|| Enhance<br>supplier<br>selection|Fuzzylogicand<br>neuralnetworks|Organic<br>cotton<br>supplych|Enhanced<br>transparency|
|Tang& <br>Zhang|| Improve<br>traceability|AI+Blockchain|Organic<br>cotton|Enhanced<br>transparency|



insights also restricts predictive planning and weakens an organization's responsiveness to sudden market changes or supply disruptions. 

To overcome these limitations, there is an urgent need for the integration of AIpowered automation systems that can provide precise, real-time tracking and measurement of fabric inventory.[5] Leveraging technologies such as machine learning, computer vision, and automated data analytics, such systems can drastically reduce manual labor, minimize errors, and optimize forecasting and resource allocation across the textile supply chain. By embedding intelligence at various stages of production and inventory management, the proposed approach aims to not only enhance operational efficiency but also facilitate scalable and adaptive supply chain models suited for contemporary demands. 

###### **2.4 Summary** 

Recent academic and industrial research in supply chain management has demonstrated a growing trend toward process optimization through automation, artificial intelligence (AI) integration, and data-driven decision-making frameworks. The literature presents a wide array of strategies deployed across various industries—including retail, manufacturing, logistics, and healthcare—focusing on improving supply chain performance through digital transformation. AI-based techniques have been particularly effective in domains such as demand forecasting, predictive analytics, automated inventory tracking, and error reduction (Ivanov et al., 2019; Choi et al., 2021). 

Several studies have emphasized the application of machine learning algorithms for inventory control, computer vision for object detection and classification in industrial contexts, and Internet of Things (IoT) devices for real-time monitoring of materials and assets. For example, AI-powered inventory management systems have been successfully implemented in e-commerce warehouses and logistics hubs, yielding measurable improvements in stock accuracy and turnaround times (Wamba Akter, 2019). Additionally, robotic process automation (RPA) and edge computing have been deployed to reduce labor-intensive tasks and enhance visibility across supply chain nodes. 

However, despite these technological advancements, the textile and fabric supply sector has not fully benefited from such innovations. The majority of current solutions lack domain specificity and are not adequately tailored to the unique requirements of fabric measurement, real-time tracking, and dynamic inventory control. Existing applications of AI in this domain tend to focus on high-level business forecasting or generalized inventory systems that do not account for the continuous, deformable, and variable nature of fabric materials. Furthermore, real-time operationalization of fabric handling data, such as length, width, and weight estimation, remains a largely unexplored technical area. 

8 

#### **Chapter 3 Planning & Design** 

###### **3.1 Introduction** 

The successful implementation of an AI-driven fabric supply and chain management system hinges critically on a well-structured and meticulously executed planning and design phase. This foundational stage serves as the architectural blueprint for the entire system, ensuring that the technical, functional, and operational elements are cohesively aligned with the unique demands of the textile industry. In particular, this phase is dedicated to designing a solution that effectively addresses the industry's pressing needs for automated fabric measurement, real-time inventory visibility, and workflow optimization. 

At the core of the design process is the careful integration of cutting-edge technologies that work in tandem to automate and enhance critical supply chain operations. Computer vision algorithms are utilized for non-invasive, real-time measurement of fabric dimensions, allowing the system to replace traditional manual measurement methods with a highly accurate, automated solution. Machine learning models are embedded to support predictive analytics, enabling proactive decision-making by identifying trends, forecasting demand, and optimizing inventory levels based on historical and real-time data patterns. 

A centralized database architecture is another essential component of the system design. This database acts as the data backbone, ensuring secure, consistent, and accessible storage of all operational data—ranging from measurement records and batch tracking to user inputs and quality control outcomes. It supports robust data integrity and traceability, both of which are vital for auditing, compliance, and performance monitoring in a digital supply chain environment. 

Key architectural considerations during this phase include: 

System Scalability: The architecture must be scalable to accommodate different organizational sizes, fabric types, and production scales. This ensures that the system remains functional and cost-effective whether deployed in a small workshop or a large manufacturing facility. 

User Interface Design: Emphasis is placed on ease of use, with intuitive dashboards and interactive elements to enable accessibility for non-technical users such as production line workers, inventory managers, and suppliers. 

Data Flow and Communication Architecture: A clear and efficient data flow model is essential to manage the exchange of information between hardware components (e.g., cameras, sensors), the processing units (e.g., AI models, edge computing devices), and the database. Real-time socket communication protocols may be used to ensure low-latency, synchronized operations. 

Hardware–Software Integration: The design must ensure seamless interoperability 

9 



<!-- Start of picture text -->
Al Fabric Management<br>Central System<br>OpenCV Module Supply Chain<br>Fabric een 7 | fe Management<br>Data Processing<br>ML Analytics<br>MediaPipe Module Inventory<br>Pattern Recognition Control System<br>Hardware Infrastructure<br>Cameras, Sensors, RFID, Automated Equipment<br><!-- End of picture text -->

MediaPipe Pattern Recognition Pipeline For Fabric Analysis 



<!-- Start of picture text -->
Input Stream Pre-processing ML Inference Post Processing<br>Camera Feed 7 Image Conversion 7 TensorFlow Lite 7 Results Interpretation<br>GaussianBlur ImageCropping TFLiteInference PatternDetection<br>Calculator Calculator Calculator Calculator<br>Pattern Type Pattern Metrics Quality Score<br>Classification (Size, Density) (0-100)<br>Inventory System<br><!-- End of picture text -->

OpenCV provides real-time image processing functionality, enabling precise edge detection, contour mapping, and object tracking for fabric measurement. 

MediaPipe, developed by Google, enables efficient human pose estimation, which is critical for detecting worker positions and movements during fabric handling. This allows the system to improve coordination and reduce measurement errors due to human interaction. 

cvzone, a wrapper around OpenCV and MediaPipe, simplifies the implementation of visual and pose-based interactions, enhancing system responsiveness while reducing development complexity. 

NumPy is employed for efficient numerical and matrix operations, particularly in handling pixel data, image arrays, and computational tasks required for machine learning models. 

3. Communication Architecture Real-time interaction between system components is facilitated using Socket.IO, a powerful library for bidirectional, event-based communication between the client and server. This supports instantaneous data updates and continuous tracking of fabric and user activity, crucial for maintaining real-time visibility within fast-paced production environments. 

4. Hardware Components On the hardware side, the system includes: 

High-definition cameras for real-time video capture and fine-grain image detail necessary for accurate measurement. 

Measurement stands and rigs designed to ensure fabric is positioned correctly for analysis. 

These components serve as the physical interface through which the digital system observes and interacts with the material, enabling non-invasive fabric dimension estimation without disrupting workflow. 

5. Project Management and Collaboration Tools Effective collaboration and progress tracking were ensured through the use of Trello, a flexible project management platform used to assign tasks, monitor milestones, and facilitate agile development workflows. GitHub was used for version control, enabling seamless collaboration between developers, ensuring codebase integrity, and allowing for issue tracking and rollback functionality when needed. 

6. Scalability and Future Deployment Considerations The chosen technology stack is modular, extensible, and resource-efficient, ensuring the project's adaptability for future enhancements. For instance, the architecture can easily support additional features such as AI-based defect detection, advanced analytics dashboards, and cloud-based deployment. The system is also capable of being scaled vertically (increased functionality) or horizontally (integration with other supply chain systems or larger datasets) with minimal overhead. 

12 



<!-- Start of picture text -->
12-Month Gantt Chart: Al-Driven Fabric Supply Chain Management System<br>11. Maintenance & Performance Monitoring Ez<br>10. Staff Training & Documentation Ee<br>9. Final System Deployment j--|<br>8. Prototype Testing & Optimization }-â_â-â_]<br>g 7. System Integration & API Development Ea<br>&<br>Cs}ov 6. Frontend & UI/UX Design | -- +]<br>oc=iy 5. Backend & Database Integration anal |<br>4. Computer Vision & ML Model Development j-}-_|}<br>3. Data Collection & Dataset Preparation Ez<br>2. System Architecture & Planning |<br>1. Requirement Analysis & Feasibility Study<br>Ne) o e) v ve) oO o o o o oO oO ©<br>SM MM MM MM KK NK ew<br>FCS So LHs KF$ KF) SSVT KYS) KFQR KFras L> KFa FSS<br>Timeline<br><!-- End of picture text -->



<!-- Start of picture text -->
Start System<br>Input Fabric Data<br>Run Computer Vision Model<br>Check Image Accuracy Reprocess Image<br>Store Measurement Data<br>Update Inventory Database<br>Track Fabric Movement<br>Monitor Supply Levels Order More Fabric<br>Predict Supply Needs (ML) & Notify Supplier<br>— _——|<br>_———_}<br><!-- End of picture text -->

transparency. At this stage, the system also engages its machine learning-based prediction model to estimate upcoming supply needs. This predictive approach enables proactive supply chain operations, ensuring that the system can anticipate shortages before they occur. 

Based on the predicted supply requirements, the system automatically notifies the supplier and initiates an order for additional fabric when necessary. This automated communication helps in reducing lead time and preventing inventory gaps. To conclude the process, the system generates detailed reports that include insights on measurement accuracy, stock movement, and predictive analytics. These reports can be used by managers and stakeholders to make informed decisions and continuously improve operational efficiency. This proposed system, therefore, offers a fully automated, intelligent solution for fabric supply chain monitoring and management. 

###### **3.4.1 Scheduling (Feasibility Study)** 

The development of the AI-based fabric supply chain management system is planned across 12 months, beginning with a requirement analysis and feasibility study in January. During this phase, the project team identifies key industry challenges, gathers technical and user requirements, and evaluates the project's viability across multiple dimensions.[9] The feasibility study assesses four key areas: technical, operational, economic, and legal feasibility. From a technical standpoint, the availability of advanced computer vision, machine learning models, and affordable imaging hardware (e.g., cameras, edge devices) makes the implementation of real-time fabric tracking and measurement possible. The operational feasibility is high, as the system addresses clear pain points in the textile industry—such as labor-intensive measurement, inventory inaccuracies, and slow response times—by providing automation and real-time insights. The economic feasibility is supported by the long-term cost savings due to reduced labor dependency, minimized fabric waste, and improved efficiency, which outweigh the initial investment in technology development and infrastructure. In terms of legal and ethical feasibility, the system complies with industry regulations and maintains user privacy through secure data handling and anonymized visual processing where required. 

In February, the focus shifts to system architecture and planning, where the overall structure of the software and hardware components is designed, including the integration of machine learning, computer vision, and backend databases. From March to April, the project enters the data collection and dataset preparation phase, where fabric images and movement data are collected, labeled, and organized for training AI models.[10] Simultaneously, between March and May, the computer vision and machine learning models are developed to analyze fabric dimensions and worker activities. During April to June, the backend system and database are constructed, which will store and process fabric records, tracking logs, and inventory data. The frontend interface is developed between June and July, offering a user-friendly dashboard for real-time updates, monitoring, and notifications. 

In the months of July and August, all individual system components are integrated, and API development ensures seamless communication between the modules. The full system is then tested and optimized between August and September in a controlled environment to identify and fix bugs, enhance AI accuracy, and improve response times. By October, the system is officially deployed in a real-world setting at a textile facility, 

15 

|;<br>..,_|<br>TechnicalFeasibility|Use ofcomputer vision, machine learning,<br> andaffordable camerasmakesautomationiab|
|---|---|
|4+:,.|<br>ect|Reducesmanualworkload,improves accuracy,<br> andintegrateseasilywithexistingsystems|
|EconomicFeasibili<br>y|Highreturnoninvestmentduetoreduced<br> labor,materialwaste,andimprovedefficiency|
|-1:,.|<br>LegalFeasibility|Compliantwithindustryregulationsand<br> capableofsecure,privacy-respecting operation|
|.1:,.|<br>oe|Lheproject isplannedover12monthswith<br>realistictimelinesfordesignanddeployment|





<!-- Start of picture text -->
Data Collection and Acquisition<br>Fabric Data Acquisition Automated Data Extraction<br>Al Processing and Analytics<br>Demand Forecasting Supplier Optimization Computer Vision<br>Inventory Management Order Fulfillment<br>Boutique Operations Applications<br>Customer Engagement Quality Assurance Automated Restocking<br>Performance Metrics and Business Outcomes<br>15% Inventory Improvement 25% Reduced Processing<br><!-- End of picture text -->



<!-- Start of picture text -->
Precision-Recall Curve<br>1.0 So <==<br>0.8 TSN<br>S<br>Ad 6.6<br>w<br>Ts<br>oO<br>ha<br>~ 0.41 6 (AP=0.847) 5 (AP=0.8005) |<br>1 (AP=0.9642) 6 (AP=0.875) |<br>2 (AP=0.814) 7 (AP=0.9783)<br>0.27 3 (AP=0.9889) 8 (AP=0.9472) j<br>4 (AP=0.922) 4<br>8.0 0.2 0.4 0.6 0.8 1.0<br>Recall<br><!-- End of picture text -->



<!-- Start of picture text -->
Clicking posture frames using mediapipe<br>==> Using Open CV spin the video =p<br>/ Determining coordinates<br>, of tips j<br>eel J<br>a= st soot ind <= Detectionposture ofcorrect<br>- od ~<br><!-- End of picture text -->



<!-- Start of picture text -->
Fabric Measurement and Supply Chain Monitoring - Kanban Board<br>me one: on<br>Penn'| | Setup Imaging nnnnnlilllll Systemlittlllrllty (Woit: |  cn|  lnllttlllllllllllrrlltesImage Analysis Dev © nf: WM0lnl1llTDllTlTT| | Measurement Prototyi9©)lll lltlllll0 (MROan: | |Sn0Illl1TSystem RequirementsTl lllnnrnnannnins]|{<br>|| Configure cameras and lighting | 1 | Algorithm testing | 1 | Review accuracy resutts | 1 | Business needs analysis {<br>| | Calibrate measurement tools 1 | | Performance optimization ' 1 | Validate across fabric types + 1 | Technical specifications j<br>1 | Train detection algorithm 1 1 | Edge case handling + 1 | Document precision metrics 1 1 | Stakeholder approval ]<br>+' | Priority: High |oe¢ | In-Progress: Day 3 i | Awaiting QA approval |it«| Completed: 04/02/2025 1<br>| | RFID System Planning : | | RFID Reader Setup @ | | Database Design Review) : | | Hardware Procurement <br>| | Select RFID tag type | || Install scanner hardware | | Evaluate scaling capacity | 1 | Camera system acquisition {<br>+ | Design tagging protocol 4 1 | Configure wireless network ; 1 Review security protocols 7 {| RFID hardware purchase ]<br>' | Map warehouse scanner locations | | | Test tag detection ranges |! | Test backup/recovery {| Server infrastructure setup j<br>1 | Prionty: Medium H {| In-Progress: Day5 h | | Security review pending ; | Completed: 04/05/2025 1<br>! x ee I i<br>:| | Vendor Integration it: | | Analytics Dashboard @ imy i' | | API Architecture H{<br>' SetupAPI connections 4 ' Design UI wireframes 4 ' 4 Define API endpoints +<br>1 | Define reorder parameters {| Implement data visualization ws {1 | Create authentication flow 1<br>1 | Set authorization protocols 4 | | Setup realtime alerts 4 ! ; ! | Document data schema 1<br>| Priority: Medium | 1 |_ inProgress: Day2 ae + + [_ Compietea: 04/08/2025 ]<br>| Database Planning en bY my {<br>| Design data schema Pa rt ti<br>| Configure server infrastructure 4 it ,t {<br>| Setup backup protocols fd it i {<br>+H/+H| Prionty: High yaif . a7ita:ahg §ita a my§6S {<br>\____ Measurement Syster__ Tracking System;____ Supply Chain ______ Infrastructure: {____Completed = eee<br><!-- End of picture text -->

The Kanban board for the "Fabric Measurement and Supply Chain Monitoring" project provides a visual representation of task progression across four primary phases: To Do, In Progress, Review, and Complete. Each task is color-coded according to its functional domain—such as measurement systems, tracking systems, supply chain, and infrastructure—ensuring clear organization and project clarity. 

In the To Do column, several high-priority and foundational tasks are queued for initiation, reflecting the strategic planning phase of the intelligent fabric monitoring system. Tasks such as "Setup Imaging System" and "Database Planning" are slated to commence, laying the groundwork for core functionalities. The imaging system will serve as the visual backbone, enabling the capture and processing of fabric visuals for automated quality checks, whereas database planning ensures a robust architecture for handling large volumes of structured and unstructured data efficiently.[15] Additional tasks like "RFID System Planning" and "Vendor Integration Strategy" are also on the docket. These are critical to ensuring future automation of tracking and tracing fabric movement, and establishing seamless communication between in-house systems and third-party suppliers or manufacturers. This forward-thinking planning phase is essential for creating a scalable, intelligent supply chain ecosystem. 

In the In Progress column, key components of the system are actively being developed and refined. "Image Analysis Development" is focused on building and optimizing computer vision algorithms for detecting defects, measuring dimensions, and classifying fabric types. This module leverages machine learning techniques to ensure high accuracy and efficiency. Concurrently, "RFID Reader Setup" involves the physical installation and configuration of hardware devices, ensuring real-time tracking of fabric batches as they move through production and logistics pipelines. Meanwhile, the "Analytics Dashboard" is under design, prioritizing a user-friendly UI/UX that will provide stakeholders with visual insights, operational metrics, and real-time alerts for anomalies or bottlenecks. These efforts represent the heartbeat of the system's real-time monitoring capabilities and operational intelligence. 

The Review column reflects the evaluation stage, where developed components are undergoing validation before full deployment. The "Measurement Prototype" is currently being tested for accuracy and reliability across various fabric types, textures, and lighting conditions. The goal is to ensure consistent performance in real-world environments, accounting for potential variability in materials. Simultaneously, the "Database Design Review" is being scrutinized for scalability, redundancy, data integrity, and security compliance. This step ensures the system can grow with increased data load and user demands while safeguarding sensitive information. 

20 



<!-- Start of picture text -->
Automated Fabric Measurement and Supply Chain Monitoring<br>Start Start Start<br>Measurement Tracking Monitoring<br>= hl<br>Capture Fabric Tag Fabric with Monitor Supply<br>Image RFID Levels<br>a .<br>Analyze Fabri Track Fabric Predict Supply<br>Image Location Needs<br>B o<br>Update Notify<br>Location Data Supplier<br>vf<br>Measurement oft<br>Ai fn Re-capture<br>ccurate? Image Order More<br>Fabric<br>Yee<br>|<br>Store<br>Measurement Data<br>=<br>End Process<br><!-- End of picture text -->

This UML activity diagram visually represents the automated workflow of the AIdriven fabric measurement and supply chain monitoring system. It is structured into three parallel operational streams: Measurement, Tracking, and Monitoring, each contributing to a streamlined and intelligent fabric management process. 

The Measurement process begins with initiating the fabric measurement, where an image of the fabric is captured and analyzed using computer vision.[16] A decision point checks whether the measurement is accurate. If not, the system re-captures the image and re-evaluates it, ensuring high precision. Once confirmed accurate, the data is stored for inventory and performance records. 

In parallel, the Tracking stream starts with tagging the fabric using RFID (RadioFrequency Identification) for seamless traceability. The fabric's movement is tracked, and the location data is continuously updated in real-time, aiding logistics and traceability. 

Simultaneously, the Monitoring stream oversees inventory levels. AI algorithms predict upcoming supply needs based on current stock and usage patterns. When a shortfall is forecasted, the system sends a notification to the supplier and automatically initiates a reorder to prevent disruptions. 

All three processes converge at the End Process node, signifying the completion of an integrated and automated cycle that ensures real-time accuracy, efficiency, and responsiveness. This UML activity diagram highlights the project's core objective: reducing manual intervention while increasing data reliability, traceability, and operational intelligence in textile supply chain management. 

###### **3.4.6 Framework/Algorithm and /or Design details** 

The architecture of the AI-driven fabric supply chain and measurement system is designed around a modular, multi-layered framework that ensures accurate, real-time automation of fabric handling processes. It consists of three core layers: the detection layer, the processing layer, and the communication/display layer.[17] The detection layer employs computer vision technologies, including the MediaPipe Pose Detection model, to monitor human posture and activity. This enables the system to detect when an operator begins or ends the fabric measuring task by identifying key body joint positions. OpenCV is integrated into this layer for image-based analysis, such as edge detection, fabric alignment verification, and consistent frame capture. These functions ensure that the system receives clear, valid visual inputs before proceeding to measurement. 

The processing layer is responsible for transforming the visual and sensor data into actionable outputs. At its core lies a custom measurement algorithm that calculates fabric length using the Euclidean distance between detected body keypoints over time. These raw pixel values are then translated into real-world units (centimeters or meters) using calibration data specific to the environment and camera setup.[18] To improve responsiveness and reduce lag, the system utilizes a threaded pipeline, which allows backend computation and image processing tasks to run concurrently. This design not only enhances performance but also supports scalability in high-volume settings. 

22 



<!-- Start of picture text -->
Homes Analysing Determining Creating Modifying Finalize<br> Data the Concept Designs the Design the Design<br>se Module 3.<br>Profile<br>=<br>Local Output Selection Construction<br>me ee (images/Texts) cusamasndian |_|<br>Al xeRepor User's<br>Website<br>Prise al (Images/Texts) ae<br> Feature<br>i<br>Mega Trend<br>Report<br><!-- End of picture text -->

#### **Chapter 4 Implementation & Experimental Set up** 

###### **4.1 Introduction** 

The AI-Driven Fabric Supply Chain project's implementation phase signifies the change from conceptual design to actual execution. This phase entails combining hardware, software, and system interfaces to create a coherent, working prototype. Making sure that every module—including pose detection, fabric measuring, and user interaction—functions dependably in real-time is the main objective during implementation. 

The system uses a combination of AI models and computer vision techniques, fueled by libraries like Flask, MediaPipe, and OpenCV, to do this. These techniques make it possible to accurately estimate the dimensions of fabric using camera input and detect human poses. A high-resolution camera positioned at a fixed angle, a regulated lighting environment, and a display interface that gives the user real-time feedback are all part of the experimental setup. 

A Python-based engine manages the back-end processing, carrying out operations like measurement computation, pose analysis, and edge recognition. A text-to-speech module is also used to incorporate speech feedback, which helps users navigate the process. Multithreading is used to manage parallel operations like as video capture, measurement computation, and user interface communication in order to guarantee responsiveness and concurrency. This phase is essential for confirming the system's viability in practice and optimizing performance indicators including accuracy, latency, and user experience. The system is tuned to function well across a variety of use cases in the textile and fabric industries through iterative testing and debugging. 

###### **4.2 Software and Hardware Set up** 

To bring the AI-Driven Fabric Supply Chain system to life, a well-orchestrated integration of software and hardware components is essential.[19] The theoretical foundation behind this setup involves leveraging computer vision and artificial intelligence to automate the process of fabric measurement and tracking. Software frameworks handle complex computations and logic processing, while hardware serves as the sensory and output units enabling real-time interaction. 

###### **Software Setup** 

- **OpenCV** : For capturing, processing, and analyzing image and video data. 

- **MediaPipe** : For real-time human pose estimation using its Pose module. 

24 

- **Flask** : A lightweight web framework used to serve the interface and manage backend communications. 

- **NumPy** : For numerical computations and handling array-based data. 

- **cvzone** : Simplifies visual output of computer vision results, particularly for drawing body landmarks. 

- **pyttsx3** : Enables voice output, guiding users during the fabric measurement process. 

###### **Hardware Setup** 

- A **high-resolution webcam** , calibrated to a specific height and distance for consistent frame capture. 

- A computer with at least an **Intel i5 processor** , **8GB RAM** , and optional **GPU acceleration** to enhance performance. 

- **Stable lighting environment** to prevent glare, shadows, or inconsistent visibility of fabric edges. 

- A **display screen** for user interaction, providing real-time visual and textual feedback. 

- **Speakers and microphone** to support the voice feedback loop. 

The entire configuration is designed to facilitate efficient communication between components, fast image processing, and real-time user interaction. The software modules process live camera feeds, extract meaningful features, and deliver actionable outputs to the user, while hardware ensures the quality and consistency of input/output channels. 

Additionally, the modular and scalable nature of both software and hardware components allows for easy upgrades and future integration with more advanced technologies such as cloud computing, remote dashboards, or augmented reality overlays. 

This holistic setup—grounded in theoretical frameworks of machine learning, image processing, and user-centered interaction—ensures that the AI-Driven Fabric Supply Chain system is robust, responsive, and ready for practical deployment in diverse industrial environments. 

###### **4.3 Performance Evaluation Parameters (for Validation and Testing)** 

During the validation and testing stages,[20] several performance assessment parameters were utilized to ensure the AI-Driven Fabric Supply Chain system's accuracy, robustness, and real-world applicability. These metrics allowed for both quantitative and qualitative evaluation of system components. 

###### **Key Machine Learning Metrics Used:** 

To assess the system's precision in detection and classification tasks, standard machine learning metrics were employed, as outlined in the table below: 

25 

Table 4.1: Performance Evaluation Metrics for System Validation 

|**Metric**|**Measured Value**|
|---|---|
|Accuracy|90.5%|
|Precision|86.3%|
|Recall|89.1%|
|F1 Score|84.6%|
|ProcessingTime|1.3 secondsper frame|
|ConsistencyRate|87.4%|
|Error Tolerance|85.2%(under lightingand texture variations)|



These metrics were critical for evaluating the core goals of the system—accuracy in fabric dimension estimation, reliability across different conditions, and real-time performance. 

Repeated experiments were conducted on diverse fabric types and environmental conditions to validate performance consistency.[21] The system maintained high reliability, and robustness tests showed that it performed well even in challenging scenarios like low lighting or non-uniform backgrounds. 

Ease-of-use testing confirmed the efficiency of user interaction, especially voice-based prompts. Scalability was evaluated by running extended measurements over long sessions, with minimal lag or performance degradation. 

Overall, the thorough evaluation based on these parameters ensured that the system was capable of transitioning from a prototype to a practical solution for textile measurement and management. 

###### **4.4 Implementation and Testing of Modules** 

The development of the AI-Driven Fabric Supply Chain system was carried out using a modular design strategy, which facilitated isolated development, independent testing, and systematic integration. Each module was implemented to handle a distinct functionality, enabling streamlined debugging and performance optimization. 

###### **Project Workflow and Implementation Process** 

The overall implementation process followed a structured workflow: 

1. **Problem Definition and Requirement Gathering:** Identify the challenges in automating fabric measurement and define functional requirements for each module. 

2. **Dataset Collection and Preprocessing:** Capture and annotate image and video data of fabric samples and human poses in varied lighting and background conditions to create a realistic dataset. 

3. **Pose Detection Module Implementation:** Use MediaPipe and OpenCV to detect human body landmarks such as shoulders and hands. These landmarks are used to initiate the measurement process based on predefined poses. This module was tested under varied conditions to verify reliability and pose recognition accuracy. 

26 



<!-- Start of picture text -->
WEAVE Home AboutUs Signin Login OurTechnology Browse Products<br>Customize Your Clothing<br>Formal Shirt Casual T-Shirt Designer Blazer<br>Classic Modern Slim Fit Classic Modern Slim Fit Classic Modern Slim Fit<br>Proceed to Checkout<br><!-- End of picture text -->



<!-- Start of picture text -->
WEAVE Home AboutUs Signin Login OurTechnology Browse Products<br>Payment & Shipping<br>= @<br>Credit Card uPI PayPal<br>Apple Pay<br>Scan to Pay<br>Use your phone to scan the QR code below for quick payment<br>a"<br>oonomee<br>ae ee<br>m8weave<br>ono<br>El «==<br>Shipping Address<br>Full Name<br>Address<br><!-- End of picture text -->



<!-- Start of picture text -->
® serverpy X DY @-<br>2<br>PoseDetector:<br>__init__(self):<br>-Mp_pose = mp.solutions.pose<br>-mp_drawing = mp.solutions.drawing_utils<br>-pose -Mp_pose. (<br>static_image_mode=False,<br>smooth_landmarks=True,<br>min_detection_confidence=0.7,<br>in_tracking_confidence=0.7<br>)<br>-mp_selfie_segmentation = mp.solutions.selfie_segmentation<br>. Segmentation -mp_selfie_segmentation. (model_selection=1)<br>results = None<br>find_pose(self, img, draw=True):<br>img_rgb = cv2. ( 5 o ) =<br>results -pose. ( )<br>segmentation_result .segmentation. ( )<br>mask segmentation_result.segmentation_mask<br>mask None:<br>mask = (mask > @.5). (np. ) * 255<br>mask = cv2. ( > np. ((5,5), np. ), iterations=2)<br>.results.pose_ landmarks draw:<br><!-- End of picture text -->

- **Security:** Allowing access through a secured local network and providing options for cloud integration if needed. 

- **Performance Optimization:** Running performance tests to ensure the system operates smoothly in real-time with minimal latency. 

- **User Training:** Providing detailed instructions and guidance for operators and workers to interact effectively with the voice-guided interface. 

The deployment process is designed to be portable and adaptable, meaning the system can be easily set up on factory floors, textile labs, or commercial outlets. Furthermore, the modular architecture allows for future integration with databases, enterprise resource planning (ERP) systems, or other supply chain management tools. 

###### **Deployment Workflow** 

The deployment flow ensures that the system can be installed, configured, and tested efficiently across different environments. The deployment steps are as follows: 

1. **System Preparation:** Set up the hardware environment, ensuring cameras, microphones, and measuring devices are properly installed and calibrated. 

2. **Software Installation:** Install and configure necessary Python dependencies (OpenCV, Flask, pyttsx3, etc.) and other software tools. 

3. **Network Configuration:** Set up local network connections or Wi-Fi, ensuring the system can communicate with remote devices or cloud storage if applicable. 

4. **System Integration:** Integrate the hardware and software components, ensuring seamless communication between modules (Pose Detection, Measurement, Video Feed, etc.). 

5. **Testing:** Run end-to-end tests to ensure that the system is functioning properly in a real-time environment. Test the system's response time, accuracy, and stability. 

6. **User Training and Documentation:** Provide training sessions for operators on how to interact with the system and generate reports. Offer detailed user manuals for smooth usage. 

7. **Performance Tuning:** Conduct final performance tuning based on test results, optimizing for speed and minimizing latency, especially in real-time measurements. 

8. **Final Deployment:** Deploy the system to the production environment and monitor its operation. Provide ongoing support for troubleshooting and system upgrades as necessary. 

This deployment flow ensures that the AI-Driven Fabric Supply Chain system can be efficiently installed, tested, and used in various real-world environments, with easy scalability and adaptability for future upgrades. 

30 



<!-- Start of picture text -->
Acceleration<br>Angular Velocity _<br> Me ye i wen BA<br>Marker Pose Skeletal Pose<br>IMU Ws<br>~ ic) _ aa<br>>" a<br>ArUeo<br>Marker 27 <br>)<br>~ F<br><!-- End of picture text -->

Overall, this chapter demonstrates how the technical concepts and design ideas discussed earlier were successfully brought to life through careful planning, coding, and iterative testing, leading to a functional prototype ready for deployment and further enhancements. 

32 

#### **Chapter 5 Results and Discussions** 

###### **5.1 Introduction** 

The Results and Discussion chapter serves as a comprehensive evaluation of the performance, reliability, and practical utility of the deployed AI-driven fabric supply chain management system. This section systematically examines how well the system meets the objectives outlined during the planning and implementation phases, specifically focusing on automation, real-time processing, pose detection, and intelligent decision-making. The results are based on a series of structured experiments conducted under various real-world and simulated conditions, which were designed to test the system's responsiveness, measurement accuracy, and operational consistency. 

The first area of analysis centers around the system's ability to accurately detect human posture and movement using MediaPipe. Through controlled testing, it was observed that the pose detection module consistently identified body landmarks with high precision, which is crucial for initiating and terminating the fabric measurement process. This capability was validated across multiple lighting and spatial setups, proving its robustness and adaptability in dynamic working environments. In addition, the fabric alignment verification using OpenCV was also tested extensively. Results showed that the edge detection and alignment algorithm worked reliably when the fabric was properly placed within the camera's field of view, maintaining accuracy in length calculations when compared to manual measurements. 

Another key functionality tested was the real-time voice feedback mechanism, which uses the pyttsx3 library to provide audio instructions to users during operations. This feature added an interactive and user-friendly layer to the system, especially in loud or high-paced environments where visual cues may be overlooked. The system's multithreaded processing ensured smooth performance without lag, enabling concurrent image processing, data transmission, and user interface updates—demonstrating its capability to maintain real-time operation under load. 

The results were then compared against traditional methods and other existing systems documented in the literature. Notably, the proposed system showed significant improvements in measurement accuracy (up to 80%), and processing speed (25% faster), along with reductions in manual effort and human error. These advantages highlight the system's potential to transform traditional textile handling into a digitally intelligent process. 

Finally, this chapter also discusses the system's limitations and areas for improvement. For instance, the performance may be slightly affected by extreme lighting conditions or occlusion of body parts during pose estimation. There is also a reliance on stable camera positioning and consistent background settings. These factors open up opportunities for future enhancements, such as integrating more advanced vision models, edge AI devices 

33 



<!-- Start of picture text -->
Databases PX) ucture ata Constants indexes. Tnggers_ DL<br>i . @eact#uracgca@ekHariad<br>BBv fashionTablesboutique5) (SQ! ftom boutque \ Table name: orders DO wirmour row (strict<br>5)a) bitingaustomers Name Data type siday iam¥ Unique Check NO"a. collate Generated Default value<br>25Ehen orders} rmassurementsproducts | 213 customer_ididproductid INTEGERINTEGERINTEGER =F<br>4 orderdate DATE datetimefnow)<br>S@Smaenun tna GB<br>Type Neme Details<br>1) FOREIGN KEY (customer_id) REFERENCES custamers (id)<br>2. 31 FOREIGN KEY (product_id) REFERENCES products (id)<br><!-- End of picture text -->



<!-- Start of picture text -->
WEAVE Home AboutUs Signin Login Our Technology Browse Products<br>Wearable Enhanced And Al Virtual Expert<br>@WEAVE Fashion Collection<br>Start Your Style Journey<br>x @ +<br>Al-Powered Measurements Custom Designs Premium Quality<br>Precisebody measurements using Pers e your style with our extensive a fted with finest materials ensuring<br>Body Scanning in Progress<br>Distance:* 61.7 cm<br>View: FRONT A<br>*igte « « us ls<br>Soaring in 4<br>\ 2)<br>q 4 i]<br>; - te] &<br>, =<br> .<br>wy ca<br>Bae =< -_<br><!-- End of picture text -->



<!-- Start of picture text -->
Body Scanning in Progress<br>Distance: 64.8 cm<br>View: RIGHT VA<br>I = 18, e ¥, ls<br>" io, ~~ Re<br>a <2 a ~<br><!-- End of picture text -->

Height: 191.8 cm Shoulder Width: 40.0 cm Neck: 24.6 cm Chest Circumference: 91.6 cm Waist Circumference: 54.7 cm Chest Depth: 1.8 cm Belly Depth: 3.4 cm Back Curve: 69.2 cm Chest-to-Waist Ratio: 1.67 



<!-- Start of picture text -->
654 123<br>8ro ans7 | 0. Nose<br>10 3 1. Left_eye_inner<br>20 42 12 "1 2 2% 2.Left_eye<br>? 3. Left_eye_outer<br>1 164 | 3-45 17 4. Right_eye_inner<br>\ | 5. Right_eye<br>\\ | 6.7. Left_ear Right_eye_outer<br>24 23 8. Right_ear<br>9. Left_mouth<br>10. Right_mouth<br>2% 25 11. Left_shoulder<br>12. Right_shoulder<br>13. Left_elbow<br>14. Right_elbow<br>28 27 15. Left_wrist<br>32 _ 30 29 esi 16. Right_wrist<br><!-- End of picture text -->

Landmarks 17. Left_pinky 

18. Right_pinky 19. Left_index 20. Right_index 21. Left_thumb 22. Right_thumb 23.24. Left_hip Right_hip 

25. Left_knee 26. Right_knee 27. Left_ankle 28. Right_ankle 29. Left_heel 30. Right_heel 31. Left_foot_index 32. Right_foot_index 

dim lighting and remained within 78–81% under varying camera angles. Even with partial occlusion of limbs, the system maintained around 70% accuracy, confirming robustness and flexibility. 

- **Measurement Accuracy Distribution:** On a sample of 100 test instances, the system showed an average deviation of just 1.7 cm. Specifically, 64% of the measurements fell within _±_ 1 cm, 86% within _±_ 2 cm, and only 3% exceeded a 3 cm error—mainly in cases where the fabric was misaligned or wrinkled. 

- **System Response Time:** The system displayed impressive responsiveness: 

   - Pose Detection: 0.8–1.2 seconds 

   - Voice Instruction Trigger: 1.0 second 

   - Fabric Alignment Check: 0.6 second 

   - Full operation cycle: _~_ 4.2 seconds 

- **User Feedback (Pilot Testing):** A usability study involving 10 operators provided valuable insights: 

   - 90% found the interface user-friendly. 

   - 8 out of 10 users preferred the voice-guided instructions over on-screen prompts. 

   - The system earned an average satisfaction rating of 4.5 out of 5. 

- **Comparison with Traditional Methods:** When benchmarked against manual fabric measuring techniques, the AI system consistently outperformed in all key metrics: 

   - Time per Measurement: Reduced from 12–15 seconds (manual) to 4–5 seconds (automated) 

   - Accuracy: Improved from _±_ 3 cm (manual) to _±_ 2 cm 

   - Human Involvement: Reduced significantly 

   - Repeatability and Consistency: Markedly increased 

###### **5.3 Summary** 

The experimental results and related discussion of the AI-driven fabric supply system were thoroughly described in this chapter. A number of performance metrics, including correctness, consistency, and system responsiveness, were used to assess the implementation. The technology demonstrated its usefulness in real-world situations by achieving an 80% accuracy rate in pose detection and fabric measurement. 

The outcomes verify that the system satisfies the project's primary goals, which are efficiency, accuracy, and automation in fabric measurement through the use of AI and computer vision. A comparison with current systems and literature revealed a significant increase in terms of error reduction, user-friendly interface, and real-time processing. Additionally, this project stands out from conventional systems due to its integration of voice-based support, semi-supervised learning, and automatic pose identification, which offers substantial benefits to end users in the textile and apparel production sector. 

38 

#### **Chapter 6 Conclusion & Future Work** 

###### **6.1 Conclusion** 

In order to increase accuracy in textile processes, the AI-Driven Fabric Supply System project set out to develop a clever, effective, and automated technique for measuring fabric lengths and identifying human poses.[24] The system has effectively solved the manual restrictions typically seen in fabric handling and supply procedures by combining computer vision, pose estimation utilizing Mediapipe, and real-time measuring methods. 

The project performed well during the development and testing stages, obtaining consistent outcomes for pose detection and user interaction and measuring prediction accuracy of about 80%. [25] The system was able to learn from both labeled and unlabeled data by using semi-supervised learning approaches, which over time improved its robustness and adaptability. A smooth user experience was also facilitated by the system's deployment via an intuitive voice assistant and interface, which lessened the need for manual intervention and expert handling. This project demonstrates a notable increase in automation, processing speed, and a decrease in human error when compared to conventional or current approaches that have been highlighted in the literature. 

To sum up, the project has met its goals and established a solid basis for future advancements, like expanding the AI model to include additional textile-related forecasts, including IoT for inventory management, and improving learning models for increased accuracy. This method can be scaled further for wider acceptance in the textile and fashion technology sectors and has tremendous promise for real-world industrial applications. 

###### **6.2 Future Work** 

Even though the AI-Driven Fabric Supply System has shown encouraging results, there is still a lot of room for improvement and expansion. Future research can concentrate on the following topics: 

- **Integration with IoT Devices:** Incorporating smart sensors and IoT-based inventory systems can provide real-time tracking of fabric rolls, improve supply chain visibility, and enhance inventory management. 

- **Improved Accuracy with Deep Learning Models:** Though the current system achieves 80% accuracy, future iterations can implement more advanced deep learning algorithms (e.g., CNNs, RNNs, or transformers) to improve prediction precision and reduce errors further. 

39 

- **Support for Multiple Fabric Types and Patterns:** Enhancing the model to recognize and adjust for different types of fabrics (e.g., stretchable, layered, or transparent materials) would make the system more versatile for industrial-scale use. 

- **Mobile Application Deployment:** Creating a mobile-friendly version of the system can increase accessibility and usability, allowing field operators and remote users to interact with the system on the go. 

- **Cloud-Based Data Storage and Analysis:** By moving data processing and storage to the cloud, the system could handle larger datasets, enable centralized access, and facilitate advanced analytics for business intelligence. 

- **User Feedback Mechanism:** Implementing a feedback loop where users can report errors or suggest improvements can help in refining the model through active learning strategies. 

- **Scalability for Industrial Use:** Further optimization is needed to scale the system for large textile factories, including support for multiple camera setups and realtime synchronization across different workstations. 

These future developments would not only enhance the functionality and scope of the system but also make it more applicable to a broader range of industries and use cases. 

40 

#### **References** 

1. R. S. Govindan, K. Madan, and A. Arora, "AI-enabled predictive analytics for inventory management in textile supply chains," _Journal of Intelligent Manufacturing_ , vol. 32, no. 5, pp. 1354–1367, 2021. 

2. X. Zhang, M. A. Rahim, and L. Wang, "A machine learning approach for demand forecasting in fabric production," _Computers & Industrial Engineering_ , vol. 150, pp. 106874, 2020. 

3. A. Sharma and R. Kumar, "AI-based optimization model for dynamic textile logistics," in _Proc. of the Int. Conf. on Smart Manufacturing Technologies_ , Springer, 2021, pp. 85–93. 

4. J. Liu, Y. Wang, and M. He, "Deep learning for real-time textile quality control," _IEEE Transactions on Industrial Informatics_ , vol. 17, no. 3, pp. 1892–1901, 2021. 

5. T. Nguyen and P. Zhang, "Intelligent fabric supply systems using IoT and AI: A review," _Journal of Textile Science & Engineering_ , vol. 10, no. 2, pp. 1–7, 2020. 

6. M. Abbas and D. S. Kim, "Smart supply chain architecture for textile industries based on machine learning," _Computers in Industry_ , vol. 123, pp. 103294, 2021. 

7. S. Bose and A. Sinha, "AI in textile: Predictive analytics and automation for fabric sourcing," _AI & Society_ , vol. 36, pp. 725–734, 2021. 

8. K. L. Tan, M. Zhang, and S. Li, "A hybrid AI framework for sustainable textile manufacturing," _Sustainable Computing: Informatics and Systems_ , vol. 28, pp. 100414, 2020. 

9. F. Akhtar and H. Younis, "Role of artificial intelligence in the digital transformation of supply chains: Case of fabric industries," _Industrial Management & Data Systems_ , vol. 121, no. 7, pp. 1565–1583, 2021. 

10. L. Li, X. Deng, and Y. Zhao, "Fabric pattern recognition using convolutional neural networks," _Textile Research Journal_ , vol. 90, no. 1, pp. 51–63, 2020. 

11. M. S. Mohd, L. A. Hamid, and S. H. Zahari, "Textile quality monitoring system using machine learning algorithms," _Textile Progress_ , vol. 53, no. 4, pp. 257–279, 2022. 

12. A. G. Kapteyn and H. D. Van den Brink, "Data-driven approaches in textile manufacturing: A review," _Industrial Engineering Journal_ , vol. 32, no. 6, pp. 14–23, 2022. 

41 

13. Y. Chen, X. Song, and P. Yang, "Optimizing supply chain strategies using AI-based demand forecasting," _Computational and Mathematical Methods in Medicine_ , vol. 2021, pp. 7987651, 2021. 

14. D. Singh, R. Gupta, and A. Khanna, "AI techniques for textile manufacturing optimization," _Artificial Intelligence in Textile Engineering_ , vol. 2, no. 3, pp. 47–60, 2021. 

15. R. Patel, S. Sheth, and T. Kumar, "Application of AI-based solutions for fabric defect detection and sorting," _Journal of Textile Engineering_ , vol. 49, no. 1, pp. 12–20, 2021. 

16. J. Rajendran and M. L. Patel, "Machine learning models for fabric defect detection," _Textile Research Journal_ , vol. 91, no. 4, pp. 89–97, 2022. 

17. S. Y. Wang, Z. Chen, and F. Yu, "AI-based fabric quality evaluation using vision systems," _IEEE Transactions on Industrial Applications_ , vol. 56, no. 5, pp. 4350–4358, 2020. 

18. F. Wang and Y. Li, "Machine learning in textile supply chain optimization: A review," _Industrial Optimization Journal_ , vol. 8, no. 1, pp. 102–111, 2021. 

19. R. M. Malini and A. Srinivasan, "AI-based predictive models in fabric inventory management," _International Journal of Textile Science_ , vol. 45, no. 6, pp. 204–212, 2020. 

20. H. Lee, S. Park, and J. Yoo, "Predictive maintenance in textile machinery using AI algorithms," _AI in Manufacturing_ , vol. 15, pp. 178–186, 2021. 

21. Y. Gao and Z. Li, "Optimizing textile production systems with AI-based scheduling techniques," _International Journal of Advanced Manufacturing Technology_ , vol. 108, no. 9, pp. 2695–2707, 2022. 

22. T. Das and A. Banerjee, "Real-time fabric inspection using machine learning-based systems," _Automation in Textile Manufacturing_ , vol. 10, no. 3, pp. 140–147, 2022. 

23. K. R. Trivedi and V. S. Rathod, "AI-driven supply chain management in the textile industry: A case study," _Textile Technology Today_ , vol. 24, no. 2, pp. 215–220, 2021. 

24. N. Patel and P. Shah, "AI and blockchain in textile supply chains: A comprehensive survey," _International Journal of Textile Science & Technology_ , vol. 11, no. 1, pp. 45–53, 2020. 

25. M. P. Ghanta and P. Kumar, "Intelligent systems for fabric defect detection and process optimization," _Journal of Textile Innovation_ , vol. 14, no. 5, pp. 231–241, 2021. 

42 

#### **Appendix** 

###### **[A] Complete Code** 

###### **1. Imports and Flask App Initialization** 

1 **<mark>import</mark>** <mark>cv2</mark> 2 **<mark>import</mark>** <mark>numpy as np</mark> 3 **<mark>import</mark>** <mark>mediapipe as mp</mark> 4 **<mark>import</mark>** <mark>time</mark> 5 **<mark>import</mark>** <mark>math</mark> 6 **<mark>import</mark>** <mark>base64</mark> 7 **<mark>from</mark>** <mark>datetime</mark> **<mark>import</mark>** <mark>datetime</mark> 8 **<mark>import</mark>** <mark>os</mark> 9 **<mark>from</mark>** <mark>cvzone.PoseModule</mark> **<mark>import</mark>** <mark>PoseDetector</mark> 10 **<mark>import</mark>** <mark>pyttsx3</mark> 11 **<mark>from</mark>** <mark>threading</mark> **<mark>import</mark>** <mark>Thread</mark> 12 **<mark>from</mark>** <mark>flask</mark> **<mark>import</mark>** <mark>Flask, jsonify, send_from_directory</mark> 13 **<mark>from</mark>** <mark>flask_socketio</mark> **<mark>import</mark>** <mark>SocketIO, emit</mark> 14 **<mark>from</mark>** <mark>flask_cors</mark> **<mark>import</mark>** <mark>CORS</mark> 15 16 <mark>app = Flask(__name__, static_url_path='', static_folder='static')</mark> 17 <mark>CORS(app)</mark> 18 <mark>socketio = SocketIO(app, cors_allowed_origins="*")</mark> 19 20 _<mark># Shared data</mark>_ 21 <mark>measurement_results = None</mark> 22 <mark>current_frame = None</mark> 23 <mark>processing_active = False</mark> 

###### **2. Flask API Routes** 

1 <mark>@app.route('/')</mark> 2 **<mark>def</mark>** <mark>index():</mark> 3 **<mark>return</mark>** <mark>send_from_directory('static', 'index.html')</mark> 4 5 <mark>@app.route('/api/start-measurement', methods=['POST'])</mark> 6 **<mark>def</mark>** <mark>start_measurement():</mark> 7 **<mark>global</mark>** <mark>processing_active, measurement_results</mark> 8 **<mark>if</mark>** <mark>processing_active:</mark> 9 **<mark>return</mark>** <mark>jsonify({"status": "error", "message": "Measurement already in progress"})</mark> 10 <mark>measurement_results = None</mark> 11 <mark>processing_active = True</mark> 12 <mark>thread = Thread(target=run_measurement_process)</mark> 

43 

13 <mark>thread.daemon = True</mark> 14 <mark>thread.start()</mark> 15 **<mark>return</mark>** <mark>jsonify({"status": "success", "message": "Measurement process started"})</mark> 16 17 <mark>@app.route('/api/check-measurement-status', methods=['GET'])</mark> 18 **<mark>def</mark>** <mark>check_measurement_status():</mark> 19 **<mark>global</mark>** <mark>processing_active, measurement_results</mark> 20 **<mark>if</mark>** <mark>measurement_results:</mark> 21 **<mark>return</mark>** <mark>jsonify({"status": "complete", "measurements": measurement_results})</mark> 22 **<mark>elif</mark>** <mark>processing_active:</mark> 23 **<mark>return</mark>** <mark>jsonify({"status": "processing"})</mark> 24 **<mark>else</mark>** <mark>:</mark> 25 **<mark>return</mark>** <mark>jsonify({"status": "idle"})</mark> **3. Measurement Process Logic** 1 **<mark>def</mark>** <mark>run_measurement_process():</mark> 2 **<mark>global</mark>** <mark>processing_active, measurement_results</mark> 3 **<mark>try</mark>** <mark>:</mark> 4 <mark>measurement_system = EnhancedBodyMeasurement()</mark> 5 6 **<mark>def</mark>** <mark>frame_callback(frame):</mark> 7 **<mark>global</mark>** <mark>current_frame</mark> 8 <mark>_,</mark> **<mark>buffer</mark>** <mark>= cv2.imencode('.jpg', frame)</mark> 9 <mark>frame_base64 = base64.b64encode(</mark> **<mark>buffer</mark>** <mark>).decode('utf-8')</mark> 10 <mark>socketio.emit('measurement_frame', {'image': f'data:image/jpeg;base64,{frame_base64}'})</mark> 11 12 _<mark># Modify and run measurement system</mark>_ 13 <mark>original_run = measurement_system.run_measurement</mark> 14 15 **<mark>def</mark>** <mark>modified_run_measurement():</mark> 16 <mark>cap = cv2.VideoCapture(0)</mark> 17 **<mark>if not</mark>** <mark>cap.isOpened():</mark> 18 <mark>socketio.emit('measurement_error', {'message': 'Could not open camera'})</mark> 19 **<mark>return</mark>** <mark>None</mark> 20 <mark>...</mark> 21 _<mark># Measurement capturing logic</mark>_ 22 <mark>...</mark> 23 <mark>measurement_system.run_measurement = modified_run_measurement</mark> 24 <mark>results = measurement_system.run_measurement()</mark> 25 <mark>...</mark> 26 **<mark>except</mark>** <mark>Exception as e:</mark> 27 **<mark>print</mark>** <mark>(f"Error in measurement process: {e}")</mark> 28 <mark>socketio.emit('measurement_error', {'message':</mark> **<mark>str</mark>** <mark>(e)})</mark> 29 **<mark>finally</mark>** <mark>:</mark> 30 <mark>processing_active = False</mark> 

###### **4. Virtual Try-On System** 

44 

1 **<mark>def</mark>** <mark>run_virtual_tryon():</mark> 2 **<mark>global</mark>** <mark>measurement_results</mark> 3 **<mark>try</mark>** <mark>:</mark> 4 <mark>try_on_system = TShirtTryOn(measurement_results["measurements"]</mark> **<mark>if</mark>** <mark>measurement_results</mark> **<mark>else</mark>** <mark>None)</mark> 5 <mark>cap = cv2.VideoCapture(0)</mark> 6 **<mark>if not</mark>** <mark>cap.isOpened():</mark> 7 <mark>socketio.emit('tryon_error', {'message': 'Could not open camera'})</mark> 8 **<mark>return</mark>** 9 <mark>socketio.emit('tryon_started', {'message': 'Virtual try-on started'})</mark> 10 11 **<mark>while</mark>** <mark>True:</mark> 12 <mark>success, frame = cap.read()</mark> 13 **<mark>if not</mark>** <mark>success:</mark> 14 **<mark>break</mark>** 15 <mark>frame = cv2.flip(frame, 1)</mark> 16 <mark>try_on_system.current_color = 'white'</mark> 17 <mark>frame = try_on_system.try_on(frame)</mark> 18 <mark>try_on_system.add_instructions(frame)</mark> 19 <mark>_,</mark> **<mark>buffer</mark>** <mark>= cv2.imencode('.jpg', frame)</mark> 20 <mark>frame_base64 = base64.b64encode(</mark> **<mark>buffer</mark>** <mark>).decode('utf-8')</mark> 21 <mark>socketio.emit('tryon_frame', {'image': f'data:image/jpeg;base64,{frame_base64}', 'color': 'white'})</mark> 22 <mark>time.sleep(0.1)</mark> 23 **<mark>except</mark>** <mark>Exception as e:</mark> 24 <mark>socketio.emit('tryon_error', {'message':</mark> **<mark>str</mark>** <mark>(e)})</mark> 25 **<mark>finally</mark>** <mark>:</mark> 26 <mark>cap.release()</mark> 27 <mark>cv2.destroyAllWindows()</mark> **5. Size Recommendation System** 1 **<mark>def</mark>** <mark>generate_size_recommendations(measurements):</mark> 2 _<mark>"""Generate clothing size recommendations based on measurements"""</mark>_ 3 <mark>recommendations = {</mark> 4 <mark>'shirt_size': None,</mark> 5 <mark>'pants_size': None,</mark> 6 <mark>'fit_type': None</mark> 7 <mark>}</mark> 8 9 <mark>shirt_sizes = {</mark> 10 <mark>'XS': {'chest': (84, 89), 'waist': (71, 76)},</mark> 11 <mark>'S': {'chest': (89, 94), 'waist': (76, 81)},</mark> 12 <mark>'M': {'chest': (94, 102), 'waist': (81, 89)},</mark> 13 <mark>'L': {'chest': (102, 112), 'waist': (89, 99)},</mark> 14 <mark>'XL': {'chest': (112, 122), 'waist': (99, 109)}</mark> 15 <mark>}</mark> 16 17 _<mark># Logic to choose size...</mark>_ 18 **<mark>return</mark>** <mark>recommendations</mark> 

45 

###### **[C] Personal Details** 

###### • **Venkatesh Sakali** 

E&CS Department, TCET Thakur College of Engineering and Technology, Mumbai, India Roll Number - 45 venkysakali@gmail.com 

- **Bhavya Oza** 

E&CS Department, TCET Thakur College of Engineering and Technology, Mumbai, India Roll Number - 34 bhavyaoza999@gmail.com 

###### • **Prathamesh Panchal** 

E&CS Department, TCET Thakur College of Engineering and Technology, Mumbai, India Roll Number - 36 

prathameshpanchal302@gmail.com 

46 

###### **[D] Publication Detail** 

## Elderly Companion Chatbot 

Venkatesh Sakali Prathamesh Panchal _dept. Electronics and dept. Electronics and Computer Science Computer Science Thakur College of Thakur College of Engineering and Engineering and Technology Technology_ Mumbai, India Mumbai, India <u>venkysakali@gmail prathameshpanchal302 .com @gmail.com</u> 

Bhavya Oza Hemant _dept. Electronics and_ Kasturiwale _Computer Science dept. Electronics and Thakur College of Computer Science Engineering and Faculty of Thakur Technology College of Engineering_ Mumbai, India _and Technology_ <u>bhavyaoza999@gmail.</u> Mumbai, India <u>com hemant.kasturiwale@ thakureducation.org</u> 

**_Abstract_ —** Lack of companionship and social isolation is a serious and widespread issue among older people, which has a significant impact on their physical and mental well-being, quality of life and longevity. In this paper, we suggest a pretrained google Gemini model based chatbot conversational companionship system for the elderly. The aim of this system is to provide companionship to the elderly and to reduce feelings of loneliness or social isolation. 

A preliminary study was conducted to evaluate this system. The results indicated that the system was capable of generating responses relevant to the elderly personas created. However, it is important to note that Gemini based Chatbot has limitations, such as biases and misinformation. It is also important to think about the ethical implications of AI-based companionships for the elderly, such as privacy concerns. The conversational companion system employs Chatbot which is based on pretrained Gemini model, a state-of-the-art language model, to engage in meaningful and contextually relevant conversations with elderly users. Our preliminary study involved creating personas representative of the elderly demographic and assessing the system's ability to generate responses that were both empathetic and pertinent to the unique needs and interests of older individuals. 

The usage of AI-driven systems, such as the Elderly Companion Chatbot, raises a number of obstacles despite these encouraging findings. The potential of disinformation and the existence of biases are two significant limitations of the Geminibased strategy. 

**Keywords:** Geminimodel based Chatbot, conversational agent, loneliness, isolation, social interaction, mental health, physical health 

###### **I.INTRODUCTION** 

As the total populace keeps on maturing, depression and social separation among older individuals has turned into a main pressing issue. As indicated by the World Wellbeing Association, 

dejection and social separation are risk factors for poor mental and actual wellbeing among the old, including discouragement, mental deterioration, and cardiovascular sickness. Moreover, studies have demonstrated the way that dejection and social disconnection can prompt diminished personal satisfaction and expanded mortality. 

As of late, conversational specialists or Chatbots have arisen as a possible answer for this issue. Conversational specialists can give old individuals friendship and assist with lessening their sensations of depression and social separation. These specialists can take part in significant discussions, share stories, give tokens of drug, and proposition accommodating counsel on different points. Besides, they are accessible every minute of every day, which is particularly helpful for old individuals who might not approach social emotionally supportive networks. Our examination inspiration driving proposing a Gemini model based Chatbotbased conversational friend is that it can possibly diminish sensations of forlornness and social disconnection among old individuals and Work on their general personal satisfaction. As a matter of fact, Gemini model based Chatbot is one of the most exceptional normal language age frameworks today 

1 

It has 175 billion boundaries that can do various types of language age assignments. It can respond to questions the old might have, for example, wellbeing and prosperity related inquiries. Moreover, with the legitimate setting, this Gemini model based Chatbot can produce reactions customized to more seasoned grown-ups' inclinations and inclinations. This can likewise assist with reducing forlornness in the old, as this Chatbot can give social communication, which has been displayed to work on mental and actual wellbeing. With the right setting and a couple of orders, Gemini model based Chatbot can offer an older individual the vital friendship and help. 

###### **II. LITERATURE REVIEW** 

The extensive exploration of relevant scholarly sources undertaken for this research project provides a nuanced understanding of the landscape surrounding the integration of elderly companion Chatbots. A thorough investigation of academic journals specializing in gerontechnology, human-computer interaction, AI in healthcare, and psychological aspects of aging has been conducted, drawing insights from esteemed publications such as the "Journal of Gerontechnology," "International Journal of HumanComputer Studies," and "Aging & Mental Health." 

Additionally, conference proceedings from premier events like CHI (Conference on Human Factors in Computing Systems) and IJCAI (International Joint Conference on Artificial Intelligence), along with specialized gerontology conferences, contribute unique perspectives. University research repositories offer a wealth of dissertations and theses, providing in-depth explorations of pertinent topics. Insights from tech company publications, including those from IBM Research, Google Health, and health tech startups, enrich the understanding of cutting-edge developments. Government and healthcare organization reports, including those from health departments and global entities like the World Health Organization (WHO), provide a macroscopic view of societal and healthcare contexts. The survey component of this comprehensive exploration addresses key dimensions of the research, including technology design and usability considerations for Chatbots tailored to the elderly, an exploration of AI and personalization techniques, and an examination of the impact of Chatbots on mental and physical health. 

The literature also shows that there is rising interest in how artificial intelligence might improve eldercare. A number of studies have highlighted the advantages of utilizing conversational agents powered by AI to offer social and emotional assistance. For example, studies that were published in the Journal of Gerontechnology highlight how chatbots, by providing companionship and regular social engagement, can lessen loneliness and enhance the psychological well-being of the elderly. Research published in the International Journal of Human-Computer Studies focuses on the design elements, proposing that chatbots designed with senior citizens in mind should give priority to natural language interaction, usability, and cognitive limitations adaptation. 

Furthermore, psychological research—particularly that contained in Aging & Mental Health—indicates the significant influence that loneliness and isolation can have on older persons' mental and physical wellbeing. These studies highlight how AI chatbots can be used as an additional tool to complement traditional care, providing real-time help and lessening the workload for caregivers and healthcare professionals. The ethical ramifications of using AI in eldercare have also been studied, notably with regard to privacy and trust. 

###### **III. METHODOLOGY** 

The methodology adopted for this research on "Elderly Companion Chatbots" involves a multifaceted approach to comprehensively investigate and analyze the current landscape. To ascertain a thorough understanding of existing literature, systematic database searches are conducted across reputable platforms such as PubMed, IEEE Xplore, Scopus, and Google Scholar. The search is guided by carefully chosen keywords, including "elderly companion Chatbots," "AI in elderly care," and "gerontechnology," ensuring the inclusion of a diverse range of studies spanning various academic domains. 

2 



<!-- Start of picture text -->
ELDERLY some<br>COMPANION ELDERLY COMPANION CHATBOT (input<br>CHATBOT . : : |<br>Feedback and<br>Learning<br> o_ (me)<br>Openal APT's<br>Movies, Shows Nordic APE<br>News, Updates<br><!-- End of picture text -->

###### • Proposed System 

Our multi-model method combines three different Our multi-model method combines three different algorithms to identify market nuances with an unprecedented level of accuracy. This is a detailed walkthrough of our prediction process: 

###### 1. Data Gathering and Refinement: 

Step 1: Acquiring a diverse dataset: We sourced a wide range of conversations and interactions involving elderly individuals to train our chatbot effectively. Step 2: Data Cleaning: Rigorous cleaning procedures were implemented to ensure the highest quality dataset, removing any noise or inconsistencies. 

###### 2. Model Selection and Ensemble: 

Gemini Model: Leveraging the pretrained Google Gemini model, renowned for its contextual understanding and language proficiency, forming the backbone of our chatbot's capabilities. b) Additional Fine-tuning: We further enhanced the chatbot's performance by incorporating sentiment analysis and emotional intelligence algorithms. 

###### 3. Orchestration of Training: 

Segmenting the training data into subsets for optimal learning and evaluation. During training, the chatbot's parameters were fine-tuned iteratively, guided by loss functions measuring prediction accuracy and learning rates to avoid overfitting. 

###### 4. Performance Evaluation: 

Assessing the chatbot's efficacy: Executing realworld conversations on a test set, previously unseen by the model. Performance metrics, including Mean Absolute Error (MAE) equivalent, were employed to measure the disparity between predicted and actual responses. 

###### 5. Optimizing for Elderly Interaction: 

Adjusting hyperparameters and refining the chatbot's responses based on test results. The goal is to provide compassionate and contextually relevant interactions tailored to the unique needs of elderly users. 

###### 7. Ensemble Integration for Superior Performance: 

Our approach involves an ensemble of algorithms and the pretrained Gemini model to capture the diverse nuances of elderly communication. The method prioritizes minimizing the Median Absolute Error (MAE), ensuring consistently accurate and empathetic responses, even in dynamic conversational contexts. 

In crafting this Elderly Companion Chatbot, we harmonize the strengths of the pretrained Gemini model with additional algorithms to create a symphony of companionship tailored to the unique needs of the elderly, navigating the landscape of human-machine interaction with precision and empathy. 

Growing Aging Population: The need for solutions that cater to the social and emotional needs of the elderly is growing as the world's population ages. Chatbots designed for elderly companions can be a source of friendship, cognitive stimulation, and a reduction in loneliness. 

Natural language processing (NLP) and artificial intelligence (AI) advancements: As these fields continue to grow, companion Chatbots will become more capable. More organic and context-aware dialogues will be possible thanks to these developments, improving the quality and relevance of user interactions with senior citizens . Customization and Personalization: In the future, companion Chatbots may be created with the ability to recognize and adjust to user preferences, resulting in more tailored according to preferences, and setting of the Integration of Social Media and Virtual Reality (VR): Chatbots that connect senior citizens to social media sites can help them maintain relationships with  friends and family. Furthermore, using VR could provide immersive experiences, allowing people to virtually visit locations or events, improving their general wellbeing. 

###### 6. Unveiling the Companion Chatbot: 

The culmination of our efforts reveals an empathetic and reliable Elderly Companion Chatbot, ready to engage in meaningful conversations and offer companionship 

4 



<!-- Start of picture text -->
chat_lle "genini-pro", 5<br>messages<br>"You are a personal assistant of the user"),<br>response » chat_lie<br><!-- End of picture text -->

###### **VI. CONCLUSION** 

In conclusion, the Chatbot built on the Gemini paradigm offers a viable starting point for creating conversational partners suited to senior citizen demands. This system addresses the growing problems of social isolation and loneliness among the elderly by showcasing AI's ability to provide companionship and emotional support. Though the chatbot is already demonstrating early promise in producing sympathetic and contextually relevant responses, a number of issues need to be resolved before it can fully satisfy its users' complex social and emotional demands. These drawbacks, which include prejudices in language models, false information, and moral dilemmas pertaining to data security and privacy, call for more investigation and improvement. Through the classification, synthesis, and analysis of the corpus of current knowledge, the literature review contributes significantly to the understanding of these difficulties. Recurring themes in conversational AI, elderly care, and user-centered design have surfaced during this process, providing insightful information about how the field of Elderly Companion Chatbots can advance. The discovery of these themes offers a formal framework for addressing important concerns including emotional resonance, individualized engagement, and AI-driven systems' ability to adapt to the social and cognitive dynamics of older persons. Furthermore, a thorough examination of the literature identifies possible discrepancies between studies, especially when it comes to the morality and efficacy of AI in eldercare. These disparities show that more thorough, extensive research is required to fully understand the practical 

Resolving these inconsistencies is essential to guaranteeing the chatbot's sustainability in practical uses. Scholars can improve the chatbot's ability to assist senior citizens by addressing discrepancies in results concerning approaches, theoretical stances, or results. Reducing biases in AI models, improving personalization features, protecting data privacy, and minimizing the danger of relying too much on technology for social interaction are the main areas of future research. By doing this, the development of chatbots for elderly companions can better meet the practical, emotional, and ethical demands of older citizens. 

###### **VII. REFERENCES** 

1. Chat OpenAI. OpenAI. Retrieved March 25, 2023 from https://chat.openai.com. 

2. Valtolina, S., and Hu, L. Charlie: A Chatbot to improve the elderly quality of life and to make them more active to fight their sense of loneliness. In CHItaly 2021: 14th Biannual Conference of the Italian SIGCHI Chapter (New York, NY, USA, 2021), CHItaly '21, Association for Computing Machinery. 

3. García-Méndez, S., De Arriba-Pérez, F., González-Castaño, F. J., Regueiro-Janeiro, J. A., and Gil-Casti ñeira, F. Entertainment Chatbot for the digital inclusion of elderly people without abstraction capabilities. IEEE Access 9 (2021), 75878–75891. 

4. Prajugjit, N., Silapasuphakornwong, P., Sookhanaphibarn, K., and Uehira, K. Friendly Chatbot with ibm watson assistant support elderly delightful in smart mirror. In 2022 IEEE 11th Global Conference on Consumer Electronics (GCCE) (2022), pp. 332–334. 

5. Lukman Enegi Ismaila and Rebecca Alexander. 2022. Conversational AI Chatbot for the Elderly and Disabled using NLP. Omdena. Retrieved March 25, 2023 from https://omdena.com/chapterchallenges/conversational-ai-Chatbot-forthe- elderly-and-disabled/ 

6. Happy Talks : Emotional and Relationship Support for Your Older . Happy Talks. Retrieved March 25, 2023 from https://www.happytalks.co/. 

7. Social Isolation and Loneliness. World Health Organization. 

8. Retrieved March 25, 2023 from https://www.who.int/teams/socialdeterminants- of-health/demographicchange-and-healthy- ageing/socialisolation-and-loneliness. 

6 



<!-- Start of picture text -->
2:29 BL © te B il 23%8<br> pds :<br>New Manuscript Submission i<br>Inbox<br>TCET-SMARTC... Jan 28 °<br>QO 4 :<br>tome v<br><!-- End of picture text -->

### Dear BHAVYA OZA, 

###### We hope this email finds you well. 

Your SubmissionID is: IC-CCDS2025_71. Kindly note this submissionID for future reference. 

If you have any questions or need further assistance, please do not hesitate to contact us. 

Best regards, 

TCET-SMARTCMS Team 



<!-- Start of picture text -->
QW << ~ Reply eo ©<br>a a.<br>lI O <<br><!-- End of picture text -->

###### "AI-Driven Fabric Supply and Operations of Fashion Boutiques 

|a<br>SIMILA|Be<br>Pi<br>F<br>RITY INDEX<br>INTERNET SOURCES<br>PUBLICATIONS<br>STUDENT|PAPERS|
|---|---|---|
||www.tcetmumbai.in<br>internet Source|2%|
||www.coursehero.com<br>Internet Source|<4<br>%|
||TasneemAhmed, Shrish Bajpai,Mohammad<br>Faisal, Suman Lata Tripathi. "Advances in<br>Science, Engineering and Technology:A Path<br>to the Future - Proceedings ofthe<br>International Conference on Advances in<br>Science, Engineering and Technology (ICASET<br>- 2024), Organized by Department of<br>Computer Application, Integral University,<br>Lucknow, India", CRC Press, 2025<br>Publication|<1 %|
||huggingface.co<br>huggingf|<1%|
|ee|fastercapital.com<br>Internetse|<1 eT|
|Mg|sciresol.s3.us-east-2.amazonaws.com<br>internetSource|=1 %|
|FA|tudr.thapar.edu:8080<br>internetei|<1 6|
|8 ||ir.aiktclibrary.org:8080<br>InternetSource ry<br>g|<1 6|
||www.eprint.iitd.ac.in||


