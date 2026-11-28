import cv2
import time
import signal
from robot import TaantrikRobot
from dashboard import Dashboard

class Application:
    def __init__(self):
        self.robot = TaantrikRobot()
        self.dashboard = Dashboard()
        self.running = True
        self.FPS = 30

        signal.signal(signal.SIGINT, self.exit_handler)
        signal.signal(signal.SIGTERM, self.exit_handler)

    def exit_handler(self, signum, frame):
        print("\nShutting down TAANTRIK...")
        self.running = False

    def run(self):
        print("Starting TAANTRIK AI Desktop Robot")
        
        self.robot.start()

        while self.running:
            self.robot.update()
            
            frame = self.dashboard.draw(self.robot)

            cv2.imshow('TAANTRIK', frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == 27:
                break

            time.sleep(1/self.FPS)

        self.robot.stop()
        cv2.destroyAllWindows()
        print("Shutdown complete")

if __name__ == "__main__":
    app = Application()
    app.run()