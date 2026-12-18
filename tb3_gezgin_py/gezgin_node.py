import ast
import math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult


def yaw_to_quaternion(yaw: float):
    return (
        0.0,
        0.0,
        math.sin(yaw / 2.0),
        math.cos(yaw / 2.0),
    )


class GezginNode(Node):
    def __init__(self):
        super().__init__('gezgin_node')
        self.declare_parameter('waypoints', [])
        wp_names = ['wp1', 'wp2', 'wp3', 'wp4', 'wp5']
        for name in wp_names:
            self.declare_parameter(name, [0.0, 0.0, 0.0])

        self.waypoints = self._load_waypoints(wp_names)

    def _load_waypoints(self, wp_names):
        raw_waypoints = self.get_parameter('waypoints').value
        if raw_waypoints:
            if isinstance(raw_waypoints, str):
                raw_waypoints = ast.literal_eval(raw_waypoints)
            if isinstance(raw_waypoints[0], (int, float)):
                return [
                    tuple(raw_waypoints[i:i + 3])
                    for i in range(0, len(raw_waypoints) - len(raw_waypoints) % 3, 3)
                ]
            return [tuple(pt) for pt in raw_waypoints]

        points = []
        for name in wp_names:
            val = self.get_parameter(name).value
            if isinstance(val, (list, tuple)) and len(val) == 3:
                points.append((float(val[0]), float(val[1]), float(val[2])))
        return points

    def make_pose(self, navigator: BasicNavigator, x: float, y: float, yaw: float) -> PoseStamped:
        pose = PoseStamped()
        pose.header.frame_id = 'map'
        pose.header.stamp = navigator.get_clock().now().to_msg()
        pose.pose.position.x = float(x)
        pose.pose.position.y = float(y)
        qx, qy, qz, qw = yaw_to_quaternion(float(yaw))
        pose.pose.orientation.x = qx
        pose.pose.orientation.y = qy
        pose.pose.orientation.z = qz
        pose.pose.orientation.w = qw
        return pose


def main(args=None):
    rclpy.init(args=args)
    node = GezginNode()
    navigator = BasicNavigator()

    if len(node.waypoints) < 5:
        node.get_logger().warn(f'Beklenen 5 nokta yerine {len(node.waypoints)} nokta bulundu.')

    navigator.waitUntilNav2Active()

    for idx, (x, y, yaw) in enumerate(node.waypoints, start=1):
        goal_pose = node.make_pose(navigator, x, y, yaw)
        node.get_logger().info(f'[{idx}/{len(node.waypoints)}] Hedefe gidiliyor: x={x:.2f}, y={y:.2f}, yaw={yaw:.2f}')
        navigator.goToPose(goal_pose)

        while not navigator.isTaskComplete():
            rclpy.spin_once(node, timeout_sec=0.2)

        result = navigator.getResult()
        if result == TaskResult.SUCCEEDED:
            node.get_logger().info(f'SONUC [{idx}]: Basarili (SUCCEEDED)')
        elif result == TaskResult.CANCELED:
            node.get_logger().warn(f'SONUC [{idx}]: Iptal edildi (CANCELED)')
        elif result == TaskResult.FAILED:
            node.get_logger().error(f'SONUC [{idx}]: Basarisiz (FAILED)')
        else:
            node.get_logger().info(f'SONUC [{idx}]: {result}')

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
