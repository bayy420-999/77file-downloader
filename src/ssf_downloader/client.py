import re
import json
import hashlib
import aiohttp
from bs4 import BeautifulSoup
from typing import Self, Optional, Tuple
from .models import UserInfo, FileDetails

class SSFClient:
    """
    An asynchronous client for interacting with the 77file.com API.

    This client handles user authentication, registration, and file detail retrieval.
    It is designed to be used as an asynchronous context manager.
    """
    BASE_URL = 'https://api.77drive.com/'

    def __init__(
        self,
        username: Optional[str] = None,
        password: Optional[str] = None,
        device_id: Optional[str] = None
    ) -> None:
        """
        Initializes the SSFClient.

        Args:
            username (Optional[str]): The username for authentication.
            password (Optional[str]): The password for authentication.
            device_id (Optional[str]): The device ID for the client.
        """
        self.username = username
        self.password = password
        self.device_id = device_id
        self.user_info: Optional[UserInfo] = None
        self._http_client = aiohttp.ClientSession()

    async def __aenter__(self) -> Self:
        """
        Enter the asynchronous context manager.

        Returns:
            Self: The instance of the SSFClient.
        """
        return self

    async def __aexit__(self, *args) -> None:
        """
        Exit the asynchronous context manager and close the HTTP client session.
        """
        await self.close()

    def _md5(self, string: str) -> str:
        """
        Computes the MD5 hash of a given string.

        Args:
            string (str): The string to hash.

        Returns:
            str: The MD5 hash of the string.
        """
        return hashlib.md5(string.encode()).hexdigest()

    def _get_wap_url(self, url: str) -> str:
        """
        Converts a 77file.com URL to its WAP equivalent.

        Args:
            url (str): The URL to convert.

        Returns:
            str: The WAP URL.
        """
        pattern = r'[https\:\/\/www\.]?77file\.com\/s\/(.*?)'
        if re.match(pattern, url):
            return f"https://www.77file.com/wap.php?action=view&s={url.split('/')[-1]}"
        return url

    async def _get_file_id(self, url: str) -> Optional[Tuple[str, str]]:
        """
        Retrieves the file ID and key from a 77file.com URL.

        Args:
            url (str): The URL of the file.

        Returns:
            Optional[Tuple[str, str]]: A tuple containing the file ID and key, or None if not found.
        """
        pattern = r"location\.href\=\'share77file\:\/\/share\?fileid\=(.*?)\&key\=(.*?)\'"
        async with self._http_client.get(url) as response:
            text = await response.text()
            html = BeautifulSoup(text, 'lxml')
            element = html.find('button', dict(id='appdown-link'))
            if element:
                onclick_attr = element.attrs.get('onclick')
                if onclick_attr:
                    match = re.match(pattern, onclick_attr)
                    if match:
                        return match.groups()
        return None

    async def close(self) -> None:
        """
        Closes the aiohttp client session.
        """
        await self._http_client.close()

    async def register(self, username: str, email: str, password: str) -> str:
        """
        Registers a new user.

        Args:
            username (str): The desired username.
            email (str): The user's email address.
            password (str): The desired password.

        Returns:
            str: The response text from the server.
        """
        async with self._http_client.post(
            'https://www.77file.com/wap_ajax.php',
            data=dict(
                action='doregister',
                u=username,
                p=password,
                p2=password,
                e=email,
                q='',
                c=''
            )
        ) as response:
            return await response.text()

    async def login(self, username: Optional[str] = None, password: Optional[str] = None) -> None:
        """
        Logs in a user and retrieves user information.

        Args:
            username (Optional[str]): The username to log in with. Defaults to the one provided at initialization.
            password (Optional[str]): The password to log in with. Defaults to the one provided at initialization.
        """
        if username and password:
            self.username = username
            self.password = password

        if not self.username or not self.password:
            raise ValueError("Username and password must be provided either during initialization or login.")

        async with self._http_client.post(
            f'{self.BASE_URL}/api/userinfo.php',
            data=dict(
                username=self.username,
                passwd=self._md5(self.password),
                login='1',
                agent=self.device_id
            )
        ) as response:
            json_string = await response.text()
            self.user_info = UserInfo(**json.loads(json_string)[0])

    async def get_file_details(self, url: str) -> FileDetails:
        """
        Retrieves the details of a file from a given URL.

        Args:
            url (str): The URL of the file.

        Returns:
            FileDetails: An object containing the file details.

        Raises:
            ValueError: If login is required before fetching file details.
        """
        if not self.user_info:
            raise ValueError("User must be logged in to get file details.")

        new_url = self._get_wap_url(url)
        file_info = await self._get_file_id(new_url)

        if not file_info:
            raise ValueError("Could not retrieve file ID and key.")

        file_id, _ = file_info

        async with self._http_client.post(
            f'{self.BASE_...
"""
        new_url = self._get_wap_url(url)
        file_id, _ = await self._get_file_id(new_url)

        async with self._http_client.post(
            f'{self.BASE_URL}/api/apidown.php',
            data=dict(
                fileid=file_id,
                down_key=self._md5(f'{file_id}downvawsvnopwqv'),
                passwd=self._md5(self.password),
                uid=self.user_info.userid,
                agent=self.device_id
            )
        ) as response:
            json_string = await response.text()
            return FileDetails(**json.loads(json_string)[0])
