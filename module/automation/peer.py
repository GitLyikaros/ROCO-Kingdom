#!/usr/bin/env python3
from module.automation.base import AutomationBase
from module.base.image_recognition import ImageRecognition
from module.base.failure_tracker import FailureTracker
from module.base.exceptions import NetworkError, DeviceResponseError, AutomationError

class PeerMode(AutomationBase):
    def __init__(self, device=None, config=None, thread=None):
        super().__init__(device, config, thread)
        self.image_recognition = ImageRecognition(config=self.config)
        self.failure_tracker = FailureTracker()
    
    def run(self):
        self.logger.info("Starting Peer mode")
        
        while self.running:
            try:
                self.set_current_state("Wait for peer state")
                if not self.wait_peer_state():
                    self.logger.info("Wait for peer state failed, restarting")
                    continue
                
                self.set_current_state("Peer state")
                if not self.peer_state():
                    self.logger.info("Peer state ended, restarting wait for peer state")
                    continue
                
                self.set_current_state("Battle state")
                if not self.battle_state():
                    self.logger.info("Battle state ended, restarting peer state")
                    continue
                    
            except Exception as e:
                if not self.handle_exception(e, "Peer mode exception"):
                    self.logger.critical("Maximum failure count reached, stopping program")
                    break
                self.logger.info("Exception recovered, restarting wait for peer state")
    
    def wait_peer_state(self):
        self.logger.info("Entering wait for peer state")
        
        while self.running:
            try:
                self.logger.info("Step 1.1: Matching friend_search")
                screenshot = self.device.screenshot()
                if screenshot is None:
                    self.logger.error("Failed to get screenshot")
                    self.sleep(1)
                    continue
                
                friend_search_pos = self.image_recognition.match_image(screenshot, 'friend_search', max_retries=10, retry_interval=1, get_new_screenshot=self.device.screenshot)
                
                if friend_search_pos is None:
                    self.logger.error("Step 1.1 failed, stopping program")
                    return False
                
                self.logger.info("Step 1.2: Matching with_friend")
                with_friend_pos = self.image_recognition.match_image(screenshot, 'with_friend', max_retries=1, retry_interval=1, get_new_screenshot=self.device.screenshot)
                
                if with_friend_pos is not None:
                    self.logger.info("Step 1.2 successful, starting peer state")
                    self.failure_tracker.clear_all_failures()
                    self.reset_failure()
                    return True
                
                self.logger.info("Step 1.2 failed, recording failure")
                self.failure_tracker.record_failure('step12')
                
                self.logger.info("Step 1.3: Matching with_friend0")
                with_friend0_pos = self.image_recognition.match_image(screenshot, 'with_friend0', max_retries=1, retry_interval=1, get_new_screenshot=self.device.screenshot)
                
                if with_friend0_pos is not None:
                    self.logger.info("Step 1.3 successful, starting peer state")
                    self.failure_tracker.clear_all_failures()
                    self.reset_failure()
                    return True
                
                self.logger.info("Step 1.3 failed, counting failures")
                self.failure_tracker.record_failure('step13')
                
                if self.failure_tracker.get_failure_count('step12') > 0 and self.failure_tracker.get_failure_count('step13') > 0:
                    self.logger.info("Step 1.2 and Step 1.3 failed consecutively, retrying 3 times")
                    
                    self.failure_tracker.clear_all_failures()
                    
                    for retry in range(3):
                        self.logger.info(f"Retry {retry + 1}/3")
                        
                        screenshot = self.device.screenshot()
                        if screenshot is None:
                            self.logger.error("Failed to get screenshot")
                            self.sleep(0.5)
                            continue
                        
                        with_friend_pos = self.image_recognition.match_image(screenshot, 'with_friend', max_retries=1, retry_interval=1, get_new_screenshot=self.device.screenshot)
                        if with_friend_pos is not None:
                            self.logger.info("Retry successful, starting peer state")
                            self.failure_tracker.clear_all_failures()
                            self.reset_failure()
                            return True
                        
                        with_friend0_pos = self.image_recognition.match_image(screenshot, 'with_friend0', max_retries=1, retry_interval=1, get_new_screenshot=self.device.screenshot)
                        if with_friend0_pos is not None:
                            self.logger.info("Retry successful, starting peer state")
                            self.failure_tracker.clear_all_failures()
                            self.reset_failure()
                            return True
                        
                        self.sleep(0.5)
                    
                    self.logger.info("All retries failed, entering Step 1.5")
                    self.failure_tracker.clear_all_failures()
                
                self.logger.info("Step 1.5: Matching with_friend_confirm")
                screenshot = self.device.screenshot()
                if screenshot is None:
                    self.logger.error("Failed to get screenshot")
                    self.sleep(0.5)
                    continue
                
                with_friend_confirm_pos = self.image_recognition.match_image(screenshot, 'with_friend_confirm', max_retries=5, retry_interval=0.5, get_new_screenshot=self.device.screenshot)
                
                if with_friend_confirm_pos is None:
                    self.logger.info("Step 1.5 failed, returning to Step 1.1")
                    continue
                
                self.logger.info(f"Step 1.6: Tapping with_friend_confirm center: {with_friend_confirm_pos}")
                self.device.tap(with_friend_confirm_pos[0], with_friend_confirm_pos[1])
                self.sleep(0.5)
                
                self.logger.info("Starting peer state")
                self.failure_tracker.clear_all_failures()
                self.reset_failure()
                return True
            except Exception as e:
                if not self.handle_exception(e, "Wait for peer state exception"):
                    return False
                continue
        
        return False
    
    def peer_state(self):
        self.logger.info("Entering peer state")
        
        while self.running:
            self.logger.info("Step 2.1: Matching friend_search and with_friend")
            screenshot = self.device.screenshot()
            if screenshot is None:
                self.logger.error("Failed to get screenshot")
                self.sleep(1)
                continue
            
            friend_search_pos = self.image_recognition.match_image(screenshot, 'friend_search', max_retries=1, retry_interval=1, get_new_screenshot=self.device.screenshot)
            with_friend_pos = self.image_recognition.match_image(screenshot, 'with_friend', max_retries=1, retry_interval=1, get_new_screenshot=self.device.screenshot)
            
            if friend_search_pos is not None and with_friend_pos is not None:
                self.logger.info("Step 2.2: Waiting 10 seconds")
                self.failure_tracker.clear_all_failures()
                self.sleep(10)
                continue
            
            self.logger.info("Step 2.1 failed, checking with_friend_confirm")
            with_friend_confirm_pos = self.image_recognition.match_image(screenshot, 'with_friend_confirm', max_retries=1, retry_interval=1, get_new_screenshot=self.device.screenshot)
            
            if with_friend_confirm_pos is not None:
                self.logger.info("with_friend_confirm found, tapping and returning to Step 2.1")
                self.device.tap(with_friend_confirm_pos[0], with_friend_confirm_pos[1])
                self.sleep(1)
                continue
            
            self.logger.info("with_friend_confirm not found, recording failure")
            self.failure_tracker.record_failure('step21')
            
            self.logger.info("Matching friend_search and with_friend0")
            friend_search_pos = self.image_recognition.match_image(screenshot, 'friend_search', max_retries=1, retry_interval=1, get_new_screenshot=self.device.screenshot)
            with_friend0_pos = self.image_recognition.match_image(screenshot, 'with_friend0', max_retries=1, retry_interval=1, get_new_screenshot=self.device.screenshot)
            
            if friend_search_pos is not None and with_friend0_pos is not None:
                self.logger.info("Step 2.2: Waiting 10 seconds")
                self.failure_tracker.clear_all_failures()
                self.sleep(10)
                continue
            
            self.logger.info("Matching friend_search and with_friend0 failed, counting failures")
            self.failure_tracker.record_failure('step21_with_friend0')
            
            if self.failure_tracker.get_failure_count('step21') > 0 and self.failure_tracker.get_failure_count('step21_with_friend0') > 0:
                self.logger.info("Consecutive failures, retrying 1 time")
                self.failure_tracker.clear_all_failures()
                
                for retry in range(1):
                    self.logger.info(f"Retry {retry + 1}/1")
                    
                    screenshot = self.device.screenshot()
                    if screenshot is None:
                        self.logger.error("Failed to get screenshot")
                        self.sleep(1)
                        continue
                    
                    friend_search_pos = self.image_recognition.match_image(screenshot, 'friend_search', max_retries=1, retry_interval=1, get_new_screenshot=self.device.screenshot)
                    with_friend_pos = self.image_recognition.match_image(screenshot, 'with_friend', max_retries=1, retry_interval=1, get_new_screenshot=self.device.screenshot)
                    
                    if friend_search_pos is not None and with_friend_pos is not None:
                        self.logger.info("Retry successful, waiting 10 seconds")
                        self.failure_tracker.clear_all_failures()
                        self.sleep(10)
                        break
                    
                    friend_search_pos = self.image_recognition.match_image(screenshot, 'friend_search', max_retries=1, retry_interval=1, get_new_screenshot=self.device.screenshot)
                    with_friend0_pos = self.image_recognition.match_image(screenshot, 'with_friend0', max_retries=1, retry_interval=1, get_new_screenshot=self.device.screenshot)
                    
                    if friend_search_pos is not None and with_friend0_pos is not None:
                        self.logger.info("Retry successful, waiting 10 seconds")
                        self.failure_tracker.clear_all_failures()
                        self.sleep(10)
                        break
                    
                    self.sleep(1)
                else:
                    self.logger.info("All retries failed, recording retry failure")
                    self.failure_tracker.record_failure('peer_state_retry')
                    
                    self.logger.info("Step 2.3: Matching charging")
                    charging_pos = self.image_recognition.match_image(screenshot, 'charging', max_retries=3, retry_interval=1, get_new_screenshot=self.device.screenshot)
                    
                    if charging_pos is not None:
                        self.logger.info("charging found, starting battle state")
                        self.failure_tracker.clear_failure('peer_state_retry')
                        if not self.battle_state():
                            self.logger.info("Battle state ended")
                        continue
                    
                    self.logger.info("charging not found, returning to Step 2.1")
                    
                    if self.failure_tracker.get_failure_count('peer_state_retry') >= 2:
                        self.logger.info("Retry failure count reached 2, starting wait for peer state")
                        self.failure_tracker.clear_all_failures()
                        return False
        
        return True
    
    def battle_state(self):
        self.logger.info("Entering battle state")
        
        while self.running:
            self.logger.info("Step 3.1: Matching charging")
            screenshot = self.device.screenshot()
            if screenshot is None:
                self.logger.error("Failed to get screenshot")
                self.sleep(1)
                continue
            
            charging_pos = self.image_recognition.match_image(screenshot, 'charging', max_retries=5, retry_interval=1, get_new_screenshot=self.device.screenshot)
            
            if charging_pos is None:
                self.logger.info("charging not found, starting peer state")
                return True
            
            self.logger.info("Step 3.3: Matching non_catch")
            non_catch_pos = self.image_recognition.match_image(screenshot, 'non_catch', max_retries=1, retry_interval=1, get_new_screenshot=self.device.screenshot)
            
            if non_catch_pos is None:
                self.logger.info("non_catch not found, recording failure")
                self.failure_tracker.record_failure('non_catch')
                
                self.logger.info("Getting new screenshot for catch matching")
                screenshot = self.device.screenshot()
                if screenshot is None:
                    self.logger.error("Failed to get screenshot")
                    self.sleep(1)
                    continue
                
                self.logger.info("Matching catch")
                catch_pos = self.image_recognition.match_image(screenshot, 'catch', max_retries=1, retry_interval=1, get_new_screenshot=self.device.screenshot)
                
                if catch_pos is None:
                    self.logger.info("Neither catch nor non_catch found, clearing failures and starting Step 3.1")
                    self.failure_tracker.clear_all_failures()
                    continue
                
                self.failure_tracker.clear_all_failures()
                
                self.logger.info("catch found, entering escape branch")
                if not self.battle_escape_branch():
                    self.logger.info("Escape branch ended")
                continue
            
            self.logger.info("non_catch found, entering charge branch")
            self.failure_tracker.clear_all_failures()
            if not self.battle_non_escape_branch():
                self.logger.info("Charge branch ended")
            continue
        
        return True
    
    def battle_escape_branch(self):
        self.logger.info("Entering escape branch")
        
        while self.running:
            self.logger.info("Step 3.1.1: Matching escape")
            screenshot = self.device.screenshot()
            if screenshot is None:
                self.logger.error("Failed to get screenshot")
                self.sleep(1)
                continue
            
            escape_pos = self.image_recognition.match_image(screenshot, 'escape', max_retries=1, retry_interval=1, get_new_screenshot=self.device.screenshot)
            
            if escape_pos is None:
                self.logger.info("escape not found, returning to battle state Step 3.1")
                return True
            
            self.logger.info(f"Step 3.1.2: Tapping escape center: {escape_pos}")
            self.device.tap(escape_pos[0], escape_pos[1])
            self.sleep(0.5)
            
            self.logger.info("Step 3.1.3: Matching escape_confirm")
            screenshot = self.device.screenshot()
            if screenshot is None:
                self.logger.error("Failed to get screenshot")
                self.sleep(1)
                continue
            
            escape_confirm_pos = self.image_recognition.match_image(screenshot, 'escape_confirm', max_retries=2, retry_interval=1, get_new_screenshot=self.device.screenshot)
            
            if escape_confirm_pos is None:
                self.logger.info("escape_confirm not found, returning to Step 3.1.1")
                continue
            
            self.logger.info("Step 3.1.4: Matching escape_confirm_yes")
            escape_confirm_yes_pos = self.image_recognition.match_image(screenshot, 'escape_confirm_yes', max_retries=1, retry_interval=1, get_new_screenshot=self.device.screenshot)
            
            if escape_confirm_yes_pos is None:
                self.logger.info("escape_confirm_yes not found, returning to Step 3.1.1")
                continue
            
            self.logger.info(f"Step 3.1.5: Tapping escape_confirm_yes center: {escape_confirm_yes_pos}")
            self.device.tap(escape_confirm_yes_pos[0], escape_confirm_yes_pos[1])
            self.sleep(1)
            
            self.logger.info("Matching escape_confirm_yes again")
            screenshot = self.device.screenshot()
            if screenshot is None:
                self.logger.error("Failed to get screenshot")
                self.sleep(1)
                continue
            
            escape_confirm_yes_pos = self.image_recognition.match_image(screenshot, 'escape_confirm_yes', max_retries=1, retry_interval=1, get_new_screenshot=self.device.screenshot)
            
            if escape_confirm_yes_pos is not None:
                self.logger.info("Popup not disappeared, returning to Step 3.1.5")
                continue
            else:
                self.logger.info("Escape successful, starting peer state")
                return True
        
        return True
    
    def battle_non_escape_branch(self):
        self.logger.info("Entering charge branch")
        
        while self.running:
            self.logger.info("Step 3.2.1: Matching charging")
            screenshot = self.device.screenshot()
            if screenshot is None:
                self.logger.error("Failed to get screenshot")
                self.sleep(1)
                continue
            
            charging_pos = self.image_recognition.match_image(screenshot, 'charging', max_retries=3, retry_interval=1, get_new_screenshot=self.device.screenshot)
            
            if charging_pos is None:
                self.logger.info("charging not found, returning to battle state Step 3.1")
                return True
            
            self.logger.info(f"Step 3.2.2: Tapping charging center: {charging_pos}")
            self.device.tap(charging_pos[0], charging_pos[1])
            self.sleep(5)
            
            self.logger.info("Step 3.2.3: Matching charging")
            screenshot = self.device.screenshot()
            if screenshot is None:
                self.logger.error("Failed to get screenshot")
                self.sleep(1)
                continue
            
            charging_pos = self.image_recognition.match_image(screenshot, 'charging', max_retries=3, retry_interval=1, get_new_screenshot=self.device.screenshot)
            
            if charging_pos is None:
                self.logger.info("charging not found, returning to battle state Step 3.1")
                return True
            
            self.logger.info("charging found, returning to Step 3.2.2")
            continue
        
        return True

class PeerModeBeta(PeerMode):
    def __init__(self, device=None, config=None, thread=None):
        super().__init__(device, config, thread)
    
    def battle_state(self):
        self.logger.info("Entering battle state (charge only)")
        
        while self.running:
            self.logger.info("Matching charging")
            screenshot = self.device.screenshot()
            if screenshot is None:
                self.logger.error("Failed to get screenshot")
                self.sleep(1)
                continue
            
            charging_pos = self.image_recognition.match_image(screenshot, 'charging', max_retries=5, retry_interval=1, get_new_screenshot=self.device.screenshot)
            
            if charging_pos is None:
                self.logger.info("charging not found, returning to peer state")
                return True
            
            self.logger.info(f"Tapping charging center: {charging_pos}")
            self.device.tap(charging_pos[0], charging_pos[1])
            self.sleep(10)
            
            self.logger.info("Matching charging again")
            screenshot = self.device.screenshot()
            if screenshot is None:
                self.logger.error("Failed to get screenshot")
                self.sleep(1)
                continue
            
            charging_pos = self.image_recognition.match_image(screenshot, 'charging', max_retries=5, retry_interval=1, get_new_screenshot=self.device.screenshot)
            
            if charging_pos is None:
                self.logger.info("charging not found, returning to peer state")
                return True
            
            self.logger.info(f"Tapping charging center: {charging_pos}")
            self.device.tap(charging_pos[0], charging_pos[1])
            self.sleep(10)
        
        return True
