from typing import List

from brainframe.api.bf_codecs import Notice
from .base_stub import BaseStub, DEFAULT_TIMEOUT


class NoticeStubMixIn(BaseStub):
    """Provides stubs to call the API that gives the notices of the server."""

    def get_notices(self, timeout=DEFAULT_TIMEOUT) -> List[Notice]:
        """Gets the notices for the people who run this installation: the ones
        that the licensing server sent, and the ones that the server makes from
        the state of its license. The ones that ended are not included.

        :param timeout: The timeout to use for this request
        :return: The notices, possibly none
        """
        req = "/api/notices"

        notices, _ = self._get_json(req, timeout)
        return [Notice.from_dict(notice) for notice in notices or []]
