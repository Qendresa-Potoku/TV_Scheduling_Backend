"""
Instance Generator - Converts scheduling parameters and YouTube streams into complete JSON instance
"""

from typing import Dict, List, Any
from datetime import datetime, timedelta
import random


# YouTube Live Streams Database (Backend Resource)
# Three main categories: technology, science, climate
YOUTUBE_STREAMS = {
    "technology": [
        {
            "channel_id": 0,
            "title": "Crux",
            "url": "https://www.youtube.com/watch?v=oXsBLbUUe3c",
            "category": "technology"
        },
        {
            "channel_id": 1,
            "title": "The Financial Express",
            "url": "https://www.youtube.com/watch?v=Gh1Mt4BSo6Y",
            "category": "technology"
        },
        {
            "channel_id": 2,
            "title": "Sen",
            "url": "https://www.youtube.com/watch?v=fO9e9jnhYK8",
            "category": "technology"
        },
        {
            "channel_id": 3,
            "title": "Dream Trips",
            "url": "https://www.youtube.com/watch?v=kWRhLLbLFE0",
            "category": "technology"
        },
    ],
    "science": [
        {
            "channel_id": 4,
            "title": "NASA",
            "url": "https://www.youtube.com/watch?v=xCrPD7tfcr0",
            "category": "science"
        },
        {
            "channel_id": 5,
            "title": "NASASpaceflight",
            "url": "https://www.youtube.com/watch?v=Jm8wRjD3xVA",
            "category": "science"
        },
        {
            "channel_id": 6,
            "title": "afarTV",
            "url": "https://www.youtube.com/watch?v=vytmBNhc9ig",
            "category": "science"
        },
        {
            "channel_id": 7,
            "title": "Space Streams",
            "url": "https://www.youtube.com/watch?v=nRkpb2NWn_4",
            "category": "science"
        },
        {
            "channel_id": 8,
            "title": "Frontiers of Infinity",
            "url": "https://www.youtube.com/watch?v=RwQPMHZHsY0",
            "category": "science"
        },
        {
            "channel_id": 9,
            "title": "Interstellar News Hub",
            "url": "http://youtube.com/watch?v=itx0IXjGEyQ",
            "category": "science"
        },
    ],
    "climate": [
        {
            "channel_id": 10,
            "title": "Interstellar News Hub (Climate)",
            "url": "https://www.youtube.com/watch?v=ToUVD_JdKvM",
            "category": "climate"
        },
        {
            "channel_id": 11,
            "title": "I love You Venice",
            "url": "https://www.youtube.com/watch?v=z7SiAaN4ogw",
            "category": "climate"
        },
    ]
}

# Category score mapping
CATEGORY_SCORES = {
    "technology": 75,
    "science": 85,
    "climate": 78,
}


class InstanceGenerator:
    """Generates complete scheduling instance from parameters and YouTube streams"""
    
    def __init__(self):
        self.streams = self._get_all_streams()
        self.category_scores = CATEGORY_SCORES
    
    def _get_all_streams(self) -> List[Dict[str, Any]]:
        """Get all YouTube streams from database"""
        all_streams = []
        all_streams.extend(YOUTUBE_STREAMS["technology"])
        all_streams.extend(YOUTUBE_STREAMS["science"])
        all_streams.extend(YOUTUBE_STREAMS["climate"])
        return all_streams
    
    def generate_instance(self, scheduling_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate complete instance JSON from scheduling parameters
        
        Args:
            scheduling_params: Dictionary containing:
                - opening_time: int (minutes from midnight)
                - closing_time: int (minutes from midnight)
                - min_duration: int (minimum program duration)
                - channels_count: int (number of channels)
                - max_consecutive_genre: int
                - switch_penalty: int
                - termination_penalty: int
                - time_preferences: List of time preference objects
        
        Returns:
            Complete instance JSON ready for algorithm
        """
        opening_time = scheduling_params["opening_time"]
        closing_time = scheduling_params["closing_time"]
        min_duration = scheduling_params["min_duration"]
        channels_count = scheduling_params["channels_count"]
        
        # Select only the required number of channels
        selected_streams = self.streams[:channels_count]
        
        # Generate channels with programs
        channels = []
        for stream in selected_streams:
            channel = self._generate_channel(
                stream,
                opening_time,
                closing_time,
                min_duration
            )
            channels.append(channel)
        
        # Build complete instance
        instance = {
            "opening_time": opening_time,
            "closing_time": closing_time,
            "min_duration": min_duration,
            "max_consecutive_genre": scheduling_params.get("max_consecutive_genre", 2),
            "channels_count": channels_count,
            "switch_penalty": scheduling_params.get("switch_penalty", 10),
            "termination_penalty": scheduling_params.get("termination_penalty", 20),
            "priority_blocks": [],  # Empty as per user requirement
            "time_preferences": scheduling_params.get("time_preferences", []),
            "channels": channels
        }
        
        return instance
    
    def _generate_channel(
        self,
        stream: Dict[str, Any],
        opening_time: int,
        closing_time: int,
        min_duration: int
    ) -> Dict[str, Any]:
        """
        Generate a channel with programs for a YouTube stream
        
        Args:
            stream: Stream information
            opening_time: Opening time in minutes
            closing_time: Closing time in minutes
            min_duration: Minimum program duration
        
        Returns:
            Channel dictionary with programs
        """
        channel_id = stream["channel_id"]
        category = stream["category"]
        title = stream["title"]
        url = stream["url"]
        
        # Generate programs that fill the time slot
        programs = self._generate_programs(
            channel_id,
            title,
            category,
            url,
            opening_time,
            closing_time,
            min_duration
        )
        
        return {
            "channel_id": channel_id,
            "programs": programs
        }
    
    def _generate_programs(
        self,
        channel_id: int,
        title: str,
        category: str,
        url: str,
        opening_time: int,
        closing_time: int,
        min_duration: int
    ) -> List[Dict[str, Any]]:
        """
        Generate program schedule for a channel
        
        Args:
            channel_id: Channel ID
            title: Stream title
            category: Stream category (technology, science, climate)
            url: YouTube URL
            opening_time: Opening time in minutes
            closing_time: Closing time in minutes
            min_duration: Minimum program duration
        
        Returns:
            List of programs
        """
        programs = []
        current_time = opening_time
        program_count = 0
        base_score = self.category_scores.get(category, 75)
        
        while current_time < closing_time:
            # Calculate program duration (between min_duration and 120 minutes)
            remaining_time = closing_time - current_time
            program_duration = min(
                min_duration + random.randint(0, 60),
                remaining_time
            )
            
            if remaining_time < min_duration:
                break
            
            program_end = min(current_time + program_duration, closing_time)
            actual_duration = program_end - current_time
            
            # Vary score slightly based on program sequence
            score = max(40, base_score + random.randint(-10, 10))
            
            program = {
                "program_id": f"{title}_program_{program_count}",
                "start": current_time,
                "end": program_end,
                "genre": category,
                "score": score,
                "url": url
            }
            
            programs.append(program)
            current_time = program_end
            program_count += 1
        
        return programs
    
    @staticmethod
    def get_all_streams_info() -> Dict[str, Any]:
        """Get information about all available streams"""
        return {
            "technology": YOUTUBE_STREAMS["technology"],
            "science": YOUTUBE_STREAMS["science"],
            "climate": YOUTUBE_STREAMS["climate"],
            "total_streams": (
                len(YOUTUBE_STREAMS["technology"]) +
                len(YOUTUBE_STREAMS["science"]) +
                len(YOUTUBE_STREAMS["climate"])
            )
        }
