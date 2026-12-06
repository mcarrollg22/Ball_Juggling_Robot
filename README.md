# Franka Emika Panda Ball Juggling 

## Team Members & Roles: 
Maya Carroll:

Abnar Fatima:

Jin Kim: Physics of the Ball, Tilt Angle of Plate, Vision Sensor 

Describe the roles and responsibilities of each member of your team. For example: Did they help with the
implementation of a certain component of the project? Did they analyze or run experiments on the
implementation to gather results or data? Did they help plot the data and write up the project description?

## Introduction: 
What is the motivation for choosing this problem? What ECSE 373robotics concepts are you using to solve
this problem? Summarize the final deliverable (i.e. what you will eventually demo)

The idea of a ball juggling robot started with wanting to involve a responsive robot with a moving object. We wanted to integrate multiple components that were covered in the course, including a vision sensor and IK solver, which resulted in using a Franka Emika Panda with a plate as an end-effector. The vision sensor is placed in the center of the plate to track the ball's movement.

<p align="center">
<img width="188" height="206" alt="image" src="https://github.com/user-attachments/assets/cddc8fea-2bb7-430c-905f-6f5bc73bc852" />
</p>

The demonstration involves two separate models, one with plate tilt and one with plate bounce.

First, in the plate-tilt model, the robot tilts the plate based on the ball's position and velocity captured by the vision sensor. This model also includes the randomly chosen color that determines the diameter of the ball. The robot can respond to recognize the different-sized ball using the vision sensor and can adapt the calculation of the tilt angle based on that information.


## Approach: 
What are the main “building blocks” of your system? How did you implement each of them? Why did you
choose to implement them this way? How did the ECSE 373 concepts you learned inform your approach to
each part? What experiments did you conduct and what data did you gather to measure the performance
of the system or define success? Include a summary flow chart of how different components in your
implementation interface with each other. What messages or data is passed between components?

Our design involved two main building blocks, the ball and robot. 

Ball: 

We first began the project by relying on CoppeliaSim's natural ball dynamics. However, we soon found the difficulty of maneuvering our robot with these natural ball dynamics and decided to proceed with more constrained ball dynamics, so that we can expect the ball's behavior when it hits the plate. 

In order to confirm the mathematics, we first replicated the ball's expected behavior on the excel. 


Robot: 

## Results: 
The results section should contain images of your final implementation, GIFs of some part of your system
in action. You can embed mp4 videos of your working implementation into the page by first uploading it
to YouTube. It should go over any quantitative data you might have gathered which can be presented as a
table, or a graphical plot. Also, talk about the performance qualitatively. Then discuss if the
implementation met the team’s pre-determined metrics of success. If it did, why was it successful? If it did
not, then what could have been done instead (offer some suggestions).

## Conclusion: 
Summarize what you did, and the result that you achieved. Discuss how the work can be further developed
or improved in the future.
