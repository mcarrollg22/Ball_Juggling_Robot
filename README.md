# Franka Emika Panda Ball Juggling 

## Team Members & Roles: 
**Maya Carroll: Impact Dynamics, Strike Control & Curved End-Effector Design**
Modeled the balls projectile kinematics and energy conservation during ball-plate collision. Implemented a minimum-jerk trajectory to sustain the energy of the ball at each bounce. Designed a 12-piece cuboid paddle to decrease horizontal ball motion.

**Abnar Fatima: Inverse Kinematics, Performance Validation**
Implemented 2 inverse kinematics solvers for the Franka arm, one in joint space and another in task space. Constructed performance tests to validate simulation results.

**Jin Kim: Ball Dynamics, Plate Orientation Control & Vision-Based State Estimate** 
Created a projectile-based ball model accounting for restitution to calculate correct plate orientation to minimize changes in the x-y ball velocity. Created the randomized color selection for the ball and incorporated the vision sensor to collect the color and position information. 


## Introduction: 

The idea of a ball juggling robot started with wanting to involve a responsive robot with a moving object. We wanted to integrate multiple components that were covered in the course, including a vision sensor and IK solver, which resulted in using a Franka Emika Panda with a plate as an end-effector. The vision sensor is placed in the center of the plate to track the ball's movement.

<p align="center">
<img width="564" height="618" alt="image" src="https://github.com/user-attachments/assets/cddc8fea-2bb7-430c-905f-6f5bc73bc852" />
</p>

The demonstration involves two separate models, one with plate tilt and one with plate bounce.

First, in the plate-tilt model, the robot tilts the plate based on the ball's position and velocity captured by the vision sensor. This model also includes the randomly chosen color that determines the diameter of the ball. The robot can respond to recognize the different-sized ball using the vision sensor and can adapt the calculation of the tilt angle based on that information.

Second, in the plate bounce model, the robot uses the ball's exact position and velocity in the z-direction throughout its free fall to predict the time of impact using a simple model of projectile motion. From this time prediction, the robot analyzes if the ball is within a set threshold to begin its upward striking motion; otherwise, the robot stays in its original position. When striking is initiated, the robot uses a min-jerk path trajectory to hold plate orientation constant throughout its upward motion so that halfway through its motion the hit on the ball is completely upward.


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

Another component of the ball was randomized in color, which was done through CoppeliaSim. In our project, we had three distinct colors - red, blue, and green - that each represented a different diameter as shown below. 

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

<p align="center">
<img width="796" height="427" alt="Screenshot 2026-12-06 at 6 11 40 PM" src="https://github.com/user-attachments/assets/5f0cf8cf-7cb2-4f67-b456-794d44f3435a" />
</p>

For striking the ball using the robot, there were a few key components in the system. First was the projectile motion model for the ball. The model takes in the ball's exact z-position and z-velocity and predicts the time that the ball will strike the plate using the equation below. Note: t is the predicted time, g = 9.8m/s^2.

<p align="center">
<img width="135" height="29.5" alt="Screenshot 2026-12-06 at 9 17 32 PM" src="https://github.com/user-attachments/assets/6d4ef5ef-ceac-4c2c-b47e-94c868061468" />
</p>

Initially we tried using the camera's prediction of the z-position and z-velocity of the ball, but that system failed since the time step of the CoppeliaSim simulation was too slow. The data from the camera gave too sparse of readings which led to delays in the movement of the arm.

After estimating a predicted time of impact, the program then calculates if that time is less than half of the duration (the time (seconds) it takes to complete 1 upward or downward motion). The timing had to be half of the duration before it started its motion since we want the plate to strike the ball halfway through its minimum-jerk trajectory to maximize the force of the hit on the ball. The program checks if t<= duration/2 (0.06s) and sets the goal position for the arm accordingly:
- FALSE: zGoal = resting height + hit height
- TRUE: zGoal = resting height

Note: hit height (0.04m) is the distance the arm will travel in one upward or downward motion. Resting height is the robot's initial height of the plate before the motion occurred.

After the goal height is set, that information is sent to the minimum jerk equations to calculate the incremental next position of the plate to smoothly reach zGoal.

<p align="center">
<img width="325" height="99" alt="Screenshot 2026-12-06 at 9 40 36 PM" src="https://github.com/user-attachments/assets/be88eb02-8b03-44a5-bb79-53fba2234e12" />
</p>

Note: xi = initial pose where z=resting height, xf = zGoal
After the plate's pose is sent to the IK solver to return joint angles to move the robot arm to the desired position.

We decided to use this approach for hitting the ball since for the ball to move back upward and gain energy we needed to have the plate apply a net upward force on top of the ball. That is why we chose to use the minimum jerk motion trajectory since it applies an accelerating motion of the plate, meaning it will apply a force onto the ball.

One major problem that was encountered was the drift of the ball when it was hit. After each hit, the ball has a small movement in the x-y direction, and at times this would cause the ball to move out of the arm's reach, causing the Jacobian in the IK solver to contain a singularity. To diminish the effects of sideways motion, we tried to have a new component at the end-effector. We designed a 12-cuboid curved bowl to place at the end of the robot arm in hopes of decreasing the ball's sideways motion during each bounce. The only problem with this model is that due to the bowl shape the height of the strike is different at each point on the bowl since the z-positions are higher at different points. Therefore, this made the simple projectile model less effective since the plate would end up striking the ball higher than its initially intended height. The other problem we found with the bowl shape is that part of the ball's energy was dissipated into its x-y motion; therefore, the total energy conserved was less, causing the ball to bounce less.

<p align="center">
  <img src="https://github.com/user-attachments/assets/30b0d5d3-97e7-4434-8a46-a64b091600d9" alt="Description of the first image" width="48%">
  <img src="https://github.com/user-attachments/assets/483b6163-df0e-45ea-9834-f07e76d9a1c2" alt="Description of the second image" width="48%">
</p>
The other approach to decrease the ball's sideways motion was implementing the plate tilt explained above. This model in practice worked with the ball striking the plate, but the resulting motion of the ball due to the plate tilt was more pronounced due to the added energy to the ball.

To test how effective striking the ball with the plate tilt was, we compared the number of bounces the ball had with a striking arm versus a non-striking arm. A successful bounce was considered to be the ball hitting off of the top face of the plate with the arm not in a gimbal lock. The summary of these findings can be found in the results section below.

_IK Solver_

We used the built-in CoppeliaSim IK solver to calculate how to move the robot to the ball given the ball’s location in world coordinates from the camera vision. The robot’s code then moves the robot to the new location, and the camera recalculates the ball’s position and updates its location. 

Since the robot’s default position had the plate pointing down, the initial target point for the IK solver is directly above joint 8 with the z-axis of the target point pointing up, in order to flip the orientation of the robot. This worked in correctly orienting the plate because the IK solver also matches the orientation of the trackpoint. We also used sim.setObjectQuaternation to set the orientation of the plate to be up, in the beginning of the code. 

One challenge we encountered was keeping the plate pointing up while the robot moves, so that the camera can be oriented correctly. Originally we did not implement a path planner that calculates the IK of multiple points to the endpoint. The IK solver used sim.moveToConfig, which has its own trajectory generator. This resulted in the robot taking random paths, and it would sometimes take long routes to the next target point. Because it wouldn’t always go straight or tilt the camera, the robot would miss the ball. 

One of the ways we tried to fix this was changing the movCallBack function. Looking at the IK solver, sim.moveToConfig calls the movCallBack function after each step, as it solves for the path. We tried to set the plate’s position in this movCallBack function using sim.setObjectQuaternation, but this did not work very well to keep the plate pointing up. 

We then tried the IK solver from our ECSE 373 class assignment 4 part 3 demo for smoother motion that kept the plate flat. At first, it worked well, and we got it to follow the ball and bounce up to 4 times (without tilt). However, the ball would bounce out of reach, and the solver would fail. But as we integrated color into the computer vision, the Python code changed from moving the trackpoint using the move_to function in the Target script to sending the coordinates as a signal. For some reason, this led to the robot freaking out, and we weren’t able to get this IK solver to work. 

As a result, we decided to switch back to the previous IK solver from our ECSE 373 class Lab 7. This IK solver worked better with the new Python code. When it did go straight, it worked well and kept the ball bouncing until it lost energy and balanced on the plate, then rolled off. 

We also later tried a minJerk path planner that calculates points along a minimum jerk trajectory for a given time duration. Finding the right duration took some tweaking, but this implementation led to less random motion. However, the ball would sometimes bounce out of range. In the future, we can experiment with this implementation and possibly increase the tilt for a higher success rate. 

## Results: 
To test how effective striking the ball with  plate tilt was, we compared the number of bounces the ball had with a striking arm versus a non-striking arm. A successful bounce was considered to be the ball hitting off of the top face of the plate reaching a minimum height of 0.05m from the top of the plate. This was to filter out any small leftover bounces and only count real ones. We ran a total of 30 trials for each condition.

<p align="center">
<img width="477" height="329" alt="Screenshot 2026-12-06 at 10 50 06 PM" src="https://github.com/user-attachments/assets/aad90de6-7be7-4d1e-aea5-aaf64f721ce3" />
</p>

The results show that the striking arm did slightly better on average at bouncing the ball. But the striking arm typically did one bounce worse than the non-striking arm. The striking arm was able to reach a higher maximum number of bounces than the non-striking arm, most likely due to the added energy to the ball. Overall, these results are not very significant in deciding which condition did better since the average bounce differs by only 4%. The biggest issue with the striking arm during each trial was that with each strike the ball gained more xy motion than it did when the ball simply bounced off. This was due to the added energy to the ball and an imperfect tilt angle of the plate. Below is a demonstration of the striking arm and non-striking arm 
[In the drive named robot 1, robot 2]

In the future to try and improve the striking-arm system, we would make the plate tilt so that the ball hits back towards the center target of the plate instead of tilting to try and minimize the ball’s xy motion. For later tests we also hope to measure how a difference in ball diameter affects the results and shows a more dramatic difference in the striking and non-striking arm.

In order to test the system and define the success rate of the IK solver, we measured how many times each of the 3 balls bounced. For a successful run, the ball would bounce 10 times on the plate, following how the Excel calculations were conducted. We had 10 runs for each of the 3 balls, for a total of 30 runs. The success rate and average number of bounces seem to be higher for the Blue ball, which had a smaller diameter. Additionally, the Blue ball had the highest number of maximum bounces of 15. During the simulation, the highest success rate was 50%, and the highest average number of bounces was 9.3 across all three balls, which was demonstrated with the Blue ball. 

Comparing this with the control, which was the IK solver with no tilt, having tilt was better. To test the control, we used our older scene code and ran 10 runs with a 0.1m diameter ball, similar to the red ball. The max number of bounces was 6, with no successful runs recorded. The ball would always end up bouncing out of reach of the robot arm. The average was 4.2 bounces. With the tilt, the statistics improved as the average number of bounces increased to 5.7 and we had more successful runs. 

<p align="center">
<img width="852" height="525" alt="image" src="https://github.com/user-attachments/assets/5b55c16d-e8ec-4ae8-ad9e-0ff6559a5ebb" />
</p>

Below is an example of a successful run using the plate tilt with the green ball. Note how the color of the ball changes at the beginning of the simulation. 

<p align="center">
<img width="800" height="495" alt="ezgif com-video-to-gif-converter (11)" src="https://github.com/user-attachments/assets/68a77507-b943-4b3b-b65b-107313ca9f40" />
</p>

Overall, while the implementation isn't close to being able to bounce/juggle a ball indefinitely, our model was able to successfully bounce the ball 10 times. In order to increase the success rate, we would explore enhancing the IK solver and combining it with the bouncing of the plate in order to keep it bouncing for longer.

## Conclusion: 
Using an IK solver, computer vision, and physics to determine the bouncing and the tilt of the plate, our group developed a juggling robot that can bounce a ball 10 times. With different-sized balls, we were able to achieve a success rate, a percentage of how many runs out of 10 in which we were able to bounce the ball 10 times, between 10 and 50%. While we demonstrated that the idea of the juggling robot is possible, our group sees that the success rate can be improved with further developments. 

With our current design, it is difficult to combine the tilt with the plate bounce as the plate bounce will exaggerate the effect of the tilt angle. Also, with the approximation of position and time delay from the vision sensor, it is difficult to calculate when the bounce should happen. In order to address this, we recommend exploration of recalculating the tilt angle with the peak height of each ball's trajectory set to zero. The change will not only increase the number of bounces per run but also achieve more realistic "juggling" motion with the robot. Another potential solution is to make the plate tilt, so the ball hits back towards the center target of the plate, instead of tilting to try and minimize the ball’s xy motion.


Another potential next step is to expand the active boundary of the robot. With our current design, the IK solver often fails and recalculates in the middle of the run when the ball is up in the air. This causes the robot to reorient itself, resulting in not enough time for the plate to be correctly oriented. Additionally, it creates restrictions on where the ball can be initially placed to complete a run without running into IK solver failure. In order to address this, we propose exploration of angle restrictions of the joints or only using an elbow-down configuration. Heavier restriction of the joints in the IK solver will increase the response time that the robot has while the ball is up in the air, subsequently increasing the number of times that the robot can hit the ball. Lastly, it will introduce a possibility of randomizing the drop location of the ball, increasing the complexity of the overall project. 
