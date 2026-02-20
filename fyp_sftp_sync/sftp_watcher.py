import os
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import paramiko
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SFTPUploader:
    """Handles SFTP connection and file operations"""
    
    def __init__(self, host, port, username, password, remote_path):
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.remote_path = remote_path
        self.sftp = None
        self.transport = None
        
    def connect(self):
        """Establish SFTP connection"""
        try:
            self.transport = paramiko.Transport((self.host, self.port))
            self.transport.connect(username=self.username, password=self.password)
            self.sftp = paramiko.SFTPClient.from_transport(self.transport)
            logger.info(f"Connected to SFTP server: {self.host}")
            
            # Ensure remote directory exists
            self._ensure_remote_dir(self.remote_path)
            
        except Exception as e:
            logger.error(f"Failed to connect to SFTP server: {e}")
            raise
    
    def _ensure_remote_dir(self, path):
        """Create remote directory if it doesn't exist"""
        try:
            self.sftp.stat(path)
        except FileNotFoundError:
            try:
                self.sftp.mkdir(path)
                logger.info(f"Created remote directory: {path}")
            except Exception as e:
                logger.error(f"Failed to create remote directory {path}: {e}")
    
    def upload_file(self, local_path, relative_path):
        """Upload a file to SFTP server"""
        try:
            remote_file = os.path.join(self.remote_path, relative_path).replace('\\', '/')
            remote_dir = os.path.dirname(remote_file)
            
            # Ensure remote directory exists
            self._ensure_remote_dir(remote_dir)
            
            self.sftp.put(local_path, remote_file)
            logger.info(f"Uploaded: {local_path} -> {remote_file}")
            
        except Exception as e:
            logger.error(f"Failed to upload {local_path}: {e}")
    
    def delete_file(self, relative_path):
        """Delete a file from SFTP server"""
        try:
            remote_file = os.path.join(self.remote_path, relative_path).replace('\\', '/')
            self.sftp.remove(remote_file)
            logger.info(f"Deleted: {remote_file}")
            
        except Exception as e:
            logger.error(f"Failed to delete {relative_path}: {e}")
    
    def disconnect(self):
        """Close SFTP connection"""
        if self.sftp:
            self.sftp.close()
        if self.transport:
            self.transport.close()
        logger.info("Disconnected from SFTP server")


class FileChangeHandler(FileSystemEventHandler):
    """Handles file system events and syncs with SFTP"""
    
    def __init__(self, sftp_uploader, watch_path):
        self.sftp_uploader = sftp_uploader
        self.watch_path = Path(watch_path).resolve()
        
    def _get_relative_path(self, file_path):
        """Get relative path from watch directory"""
        return str(Path(file_path).relative_to(self.watch_path))
    
    def on_created(self, event):
        """Handle file creation"""
        if not event.is_directory:
            logger.info(f"File created: {event.src_path}")
            relative_path = self._get_relative_path(event.src_path)
            self.sftp_uploader.upload_file(event.src_path, relative_path)
    
    def on_modified(self, event):
        """Handle file modification"""
        if not event.is_directory:
            logger.info(f"File modified: {event.src_path}")
            relative_path = self._get_relative_path(event.src_path)
            self.sftp_uploader.upload_file(event.src_path, relative_path)
    
    def on_deleted(self, event):
        """Handle file deletion"""
        if not event.is_directory:
            logger.info(f"File deleted: {event.src_path}")
            relative_path = self._get_relative_path(event.src_path)
            self.sftp_uploader.delete_file(relative_path)
    
    def on_moved(self, event):
        """Handle file move/rename"""
        if not event.is_directory:
            logger.info(f"File moved: {event.src_path} -> {event.dest_path}")
            # Delete old file
            old_relative = self._get_relative_path(event.src_path)
            self.sftp_uploader.delete_file(old_relative)
            # Upload new file
            new_relative = self._get_relative_path(event.dest_path)
            self.sftp_uploader.upload_file(event.dest_path, new_relative)


def main():
    # SFTP Configuration
    SFTP_HOST = "sftp.example.com"
    SFTP_PORT = 22
    SFTP_USERNAME = "your_username"
    SFTP_PASSWORD = "your_password"
    SFTP_REMOTE_PATH = "/remote/path"
    
    # Local directory to watch
    WATCH_PATH = "./watch_folder"
    
    # Create watch directory if it doesn't exist
    os.makedirs(WATCH_PATH, exist_ok=True)
    
    # Initialize SFTP uploader
    sftp_uploader = SFTPUploader(
        SFTP_HOST,
        SFTP_PORT,
        SFTP_USERNAME,
        SFTP_PASSWORD,
        SFTP_REMOTE_PATH
    )
    
    try:
        # Connect to SFTP server
        sftp_uploader.connect()
        
        # Set up file system observer
        event_handler = FileChangeHandler(sftp_uploader, WATCH_PATH)
        observer = Observer()
        observer.schedule(event_handler, WATCH_PATH, recursive=True)
        observer.start()
        
        logger.info(f"Watching directory: {WATCH_PATH}")
        logger.info("Press Ctrl+C to stop...")
        
        # Keep the script running
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        logger.info("Stopping file watcher...")
        observer.stop()
        observer.join()
        
    except Exception as e:
        logger.error(f"Error: {e}")
        
    finally:
        sftp_uploader.disconnect()


if __name__ == "__main__":
    main()
