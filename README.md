# Franka Emika Panda Ball Juggling 

## Team Members & Roles: 
Maya Carroll: Bouncing of the Plate

Abnar Fatima: IK solver, Comparing Result

Jin Kim: Physics of the Ball, Tilt Angle of the Plate, Vision Sensor 

SHOULD REMOVE: Describe the roles and responsibilities of each member of your team. For example: Did they help with the
implementation of a certain component of the project? Did they analyze or run experiments on the
implementation to gather results or data? Did they help plot the data and write up the project description?

## Introduction: 
SHOULD REMOVE: What is the motivation for choosing this problem? What ECSE 373robotics concepts are you using to solve
this problem? Summarize the final deliverable (i.e. what you will eventually demo)

The idea of a ball juggling robot started with wanting to involve a responsive robot with a moving object. We wanted to integrate multiple components that were covered in the course, including a vision sensor and IK solver, which resulted in using a Franka Emika Panda with a plate as an end-effector. The vision sensor is placed in the center of the plate to track the ball's movement.

<p align="center">
<img width="564" height="618" alt="image" src="https://github.com/user-attachments/assets/cddc8fea-2bb7-430c-905f-6f5bc73bc852" />
</p>

The demonstration involves two separate models, one with plate tilt and one with plate bounce.

First, in the plate-tilt model, the robot tilts the plate based on the ball's position and velocity captured by the vision sensor. This model also includes the randomly chosen color that determines the diameter of the ball. The robot can respond to recognize the different-sized ball using the vision sensor and can adapt the calculation of the tilt angle based on that information.


## Approach: 
SHOULD REMOVE: What are the main “building blocks” of your system? How did you implement each of them? Why did you
choose to implement them this way? How did the ECSE 373 concepts you learned inform your approach to
each part? What experiments did you conduct and what data did you gather to measure the performance
of the system or define success? Include a summary flow chart of how different components in your
implementation interface with each other. What messages or data is passed between components?

Our design involved two main building blocks, the ball and robot. 

**Ball:** 

We first began the project by relying on CoppeliaSim's natural ball dynamics. However, we soon found the difficulty of maneuvering our robot with these natural ball dynamics and decided to proceed with more constrained ball dynamics, so that we can expect the ball's behavior when it hits the plate. 

In order to confirm the mathematics, we first replicated the ball's expected behavior in Excel. By using a set initial horizontal velocity and restitution, e, how much of the normal speed the ball retains as it rebounds in the opposite direction, we were able to find the theta, tilt angle for the plate to set the horizontal velocity of the ball after it hits the plate equal to zero to bounce the ball straight up again. In CoppeliaSim, the ball's restitution was set to 0.8. In addition, we set the ball's gravity to 0.5g to increase the time of ball drop, giving our vision sensor more time to calculate the position. 

<p align="center">
<img width="938" height="527" alt="image" src="https://github.com/user-attachments/assets/7299ba30-5876-436e-b23c-78d23d63a3c4" />
</p>

Another component of the ball was randomized color. In our project, we had three distinct colors - red, blue, and green - that each represented a different diameter as shown below. 

<p align="center">
<img width="234" height="92" alt="image" src="https://github.com/user-attachments/assets/21736c48-e2a9-4c0c-b394-526821925ead" />
</p>

**Robot:** 

Using the information gathered from Excel and the restitution of the ball, 0.8, we moved the plate so that when a theta angle is calculated, the robot will turn the plate around the world's Y axis. In order to avoid the magnitude of the angle keeping on adding up, each time theta  = 0°, the orientation is saved so that the new angles apply to that orientation, not to the previous angle. To avoid large tilts that push the ball out of the robot's movement range, we set the maximum magnitude of the angle to 5°. Lastly, in order to ensure that 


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
