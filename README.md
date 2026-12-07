# Franka Emika Panda Ball Juggling 

## Team Members & Roles: 
**Maya Carroll: Impact Dynamics, Strike Control & Curved End-Effector Design**
Modeled the balls projectile kinematics and energy conservation during ball-plate collision. Implemented a minimum-jerk trajectory to sustain the energy of the ball at each bounce. Designed a 12-piece cuboid paddle to decrease horizontal ball motion.

**Abnar Fatima: Inverse Kinematics, Performance Validation**
Implemented 2 inverse kinematics solvers for the Franka arm, one in joint-space another in task space. Constructed performance tests to validate simulation results.

**Jin Kim: Ball Dynamics, Plate Orientation Control & Vision-Based State Estimate** 
Created a projectile-based ball model accounting for restitution to calculate correct plate orientation to minimize changes in the x-y ball velocity. Created the randomized color selection for the ball and incorporated the vision sensor to collect the color and position information. 


## Introduction: 

The idea of a ball juggling robot started with wanting to involve a responsive robot with a moving object. We wanted to integrate multiple components that were covered in the course, including a vision sensor and IK solver, which resulted in using a Franka Emika Panda with a plate as an end-effector. The vision sensor is placed in the center of the plate to track the ball's movement.

<p align="center">
<img width="564" height="618" alt="image" src="https://github.com/user-attachments/assets/cddc8fea-2bb7-430c-905f-6f5bc73bc852" />
</p>

The demonstration involves two separate models, one with plate tilt and one with plate bounce.

First, in the plate-tilt model, the robot tilts the plate based on the ball's position and velocity captured by the vision sensor. This model also includes the randomly chosen color that determines the diameter of the ball. The robot can respond to recognize the different-sized ball using the vision sensor and can adapt the calculation of the tilt angle based on that information.

Second, the plate bounce model, the robot uses the balls exact position and velocity in the z-direction throughout its free fall to predict the time of impact using a simple model of projectile motion. From this time prediction the robot analyzes if the ball is within a set threshold to begin its upward striking motion otherwise the robot stays in its original position. When striking is initiated the robot uses a min-jerk path trajectory to hold plate orientation constant throughout its upward motion so that halfway through its motion the hit on the ball is completely upward.


## Approach: 

Our design involved two main building blocks, the ball and robot. The position of the ball was measured with the vision sensor in Python; then the information was sent over to CoppeliaSim to the robot, which calculated the tilt angle or the plate bounce that set the target point for the IK solver to move the robot's end-effector to. Then, the robot's end-effector shaped as a plate would interact with the ball, resetting its position and subsequently starting the process flow loop again. 

<p align="center">
<img width="984" height="528" alt="image" src="https://github.com/user-attachments/assets/19662845-2876-495f-952e-d351f6bd9d53" />
</p>

**Ball:** 

We first began the project by relying on CoppeliaSim's natural ball dynamics. However, we soon found the difficulty of maneuvering our robot with these natural ball dynamics and decided to proceed with more constrained ball dynamics, so that we can expect the ball's behavior when it hits the plate. 

In order to confirm the mathematics, we first replicated the ball's expected behavior in Excel for 10 bounces, which became our measurement of success in the simulation. By using a set initial horizontal velocity and restitution, e, how much of the normal speed the ball retains as it rebounds in the opposite direction, we were able to find the theta, tilt angle for the plate to set the horizontal velocity of the ball after it hits the plate equal to zero to bounce the ball straight up again. In CoppeliaSim, the ball's restitution was set to 0.8. In addition, we set the ball's gravity to 0.5g to increase the time of ball drop, giving our vision sensor more time to calculate the position. 

<p align="center">
<img width="938" height="527" alt="image" src="https://github.com/user-attachments/assets/7299ba30-5876-436e-b23c-78d23d63a3c4" />
</p>

Another component of the ball was randomized color, which was done through CoppeliaSim. In our project, we had three distinct colors - red, blue, and green - that each represented a different diameter as shown below. 

<p align="center">
<img width="234" height="92" alt="image" src="https://github.com/user-attachments/assets/21736c48-e2a9-4c0c-b394-526821925ead" />
</p>

**Robot:** 

_Computer Vision_

One of the demonstrated main course concepts is computer vision. Computer vision detected the ball's color and the position. Using the RGB code scale, the Python code recognized the randomized color and assigned the known diameter of that ball to the position calculation. First, we calculated the left, right, bottom, and top pixel locations of the ball to figure out the current diameter and the center of the ball. Then, by comparing the known to the current diameter, we measured how far the current center of the ball is from the center of the image in pixels and converted it to the position in the camera's frame.

<p align="center">
<img width="385" height="41" alt="image" src="https://github.com/user-attachments/assets/f132c44c-30d6-4d09-9013-0100a7a57500" />
</p>

Then, using the camera's position in the world frame, the position in the camera's frame was converted to the position in the world's frame using a rotation matrix. 

<p align="center">
<img width="425" height="26" alt="image" src="https://github.com/user-attachments/assets/88c7a030-89ef-4cf7-abbc-4d4b06d9b3ea" />
</p>

_Tilt Angle of the Plate_

Using the information gathered from Excel and the restitution of the ball, 0.8, we moved the plate so that when a theta angle is calculated, the robot will turn the plate around the world's Y axis. In order to avoid the magnitude of the angle keeping on adding up, each time theta  = 0°, the orientation is saved so that the new angles apply to that orientation, not to the previous angle. To avoid large tilts that push the ball out of the robot's movement range, we set the maximum magnitude of the angle to 5°. Lastly, when the impact speed was below 0.2 m/s, the angle was set to 0°, which is shown when the ball is balanced on top of the plate in the end of the simulation. 

_Bouncing of the Plate_

SHOULD REMOVE: What are the main “building blocks” of your system? How did you implement each of them? Why did you choose to implement them this way? How did the ECSE 373 concepts you learned inform your approach to each part? What experiments did you conduct and what data did you gather to measure the performance of the system or define success? Include a summary flow chart of how different components in your implementation interface with each other. What messages or data are passed between components?

<p align="center">
<img width="796" height="427" alt="Screenshot 2026-12-06 at 6 11 40 PM" src="https://github.com/user-attachments/assets/5f0cf8cf-7cb2-4f67-b456-794d44f3435a" />
</p>
For striking the ball using the robot there were a few key components in the system. First was the projectile motion model for the ball. The model takes in the balls exact z-position and z-velocity and predicts the time that the ball will strike the plate using the equation below. Note: t is the predicted time, g = 9.8m/s^2.
<p align="center">
<img width="541" height="119" alt="Screenshot 2026-12-06 at 9 17 32 PM" src="https://github.com/user-attachments/assets/6d4ef5ef-ceac-4c2c-b47e-94c868061468" />
</p>
Initially we tried using the cameras prediction of the z-positon and z-velocity of the ball but that system failed since the time step of the CoppeliaSim simulation was too slow. The data from the camera gave too sparse of readings which lead to delays in the movement of the arm.

After estimating a predicted time of impact the program then calculates if that time is less than half of the duration (the time (seconds) it takes to complete 1 upward or downward motion). The timing had to be half of the duration before it started its motion since we want the plate to strike the ball halfway through its minimum-jerk trajectory to maximize the force of the hit on the ball. The program checks if t<= duration/2 (0.06s) and sets the goal position for the arm accordingly:
- FALSE: zGoal = resting height + hit height
- TRUE: zGoal = resting height
note: hit height (0.04m) is the distance the arm will travel in one upward or downward motion. Resting height is the robots initial height of the plate before the motion occured.

After the goal height is set that information is sent to the minimum jerk equations to calculate incremental next position of the plate to smoothly reach zGoal.
<p align="center">
<img width="870" height="264" alt="Screenshot 2026-12-06 at 9 40 36 PM" src="https://github.com/user-attachments/assets/be88eb02-8b03-44a5-bb79-53fba2234e12" />
</p>
Note: xi = initial pose, xf = 


_IK Solver_


## Results: 
SHOULD REMOVE: The results section should contain images of your final implementation, GIFs of some part of your system
in action. You can embed mp4 videos of your working implementation into the page by first uploading it
to YouTube. It should go over any quantitative data you might have gathered which can be presented as a
table, or a graphical plot. Also, talk about the performance qualitatively. Then discuss if the
implementation met the team’s pre-determined metrics of success. If it did, why was it successful? If it did
not, then what could have been done instead (offer some suggestions).




## Conclusion: 
SHOULD REMOVE: Summarize what you did, and the result that you achieved. Discuss how the work can be further developed
or improved in the future.

_Further Developments_

