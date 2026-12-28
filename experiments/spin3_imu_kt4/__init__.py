"""KT-4: Real 6-DoF IMU Attitude Estimation Kill-Test for Spin(3) + M_reset + quat_to_so3_6d.

Compares:
  1. DirectGyro             (open-loop quaternion dead reckoning)
  2. Madgwick               (train-tuned 6-DoF gradient-descent IMU filter)
  3. InEKF                  (train-tuned 6-state Right-Invariant / Error-State Attitude + Bias EKF)
  4. InEKF_Residual_MLP     (hybrid tuned InEKF + learned causal residual & adaptive covariance MLP)
  5. GRU                    (matched-budget standard coordinate GRU initialized from quat_to_so3_6d(q0))
  6. FrameAligned_GRU       (matched-budget body-frame delta-quaternion GRU with gravity feedback)
  7. Spin3_ParallelScan     (ours: O(log T) associative Spin(3) x {0,1} reset scan + quat_to_so3_6d)
  8. Spin3_GravityFusion    (labeled sequential O(T) closed-loop Spin(3) architectural variant)
"""
