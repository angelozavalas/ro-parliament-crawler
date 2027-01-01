"""Module responsible for crawling speaker info."""
import re
from framework.core.navigation import UrlBuilder
from framework.core.navigation import Browser


class SpeakerInfoParser:
    """Parse the speaker information."""

    def __init__(self):
        """Create a new instance of the class."""
        self.__ulr_builder = UrlBuilder()

    def parse(self, element):
        """Parse speaker info from the provided element.

        Parameters
        ----------
        element: etree.Element, required
            The element to parse.

        Returns
        -------
        speaker: dict
            The parsed speaker information.
        """
        name_element = self.__get_name_element(element)
        if name_element is None:
            return None

        name_with_prefix = name_element.text_content()
        speaker_text = element.text_content().strip()

        speaker = {
            'text': speaker_text,
            'full_name': self.__parse_full_name(speaker_text),
            'profile_url': self.__parse_profile_url(element),
            'sex': self.__parse_speaker_sex(name_with_prefix),
            'annotation': self.__parse_annotation(speaker_text)
        }

        return speaker

    def __get_name_element(self, element):
        """Get the name element from the provided element, if present.

        Parameters
        ----------
        element: etree.Element, required
            The parent element from which to extract name element.

        Returns
        -------
        name_element: etree.Element
            The name element if present; None otherwise.
        """
        fonts = [f for f in element.iterdescendants(tag='font')]
        if len(fonts) == 0:
            # The element doesn't contain the name of a speaker
            return None

        return fonts[0]

    def __parse_speaker_sex(self, name_with_prefix):
        """Parse speaker sex from the text containing name and prefix.

        Parameters
        ----------
        name_with_prefix: str, required
            The name and prefix of the speaker.

        Returns
        -------
        sex: str
            'M' if the name starts with 'Domnul', 'F' if it starts with 'Doamna'/"Doamnă";
            None when the prefix is missing or unrecognised.
        """

        prefix = name_with_prefix.strip().lower()
        if prefix.startswith("domnul"):
            return 'M'
        if prefix.startswith("doamna") or prefix.startswith("doamnă"):
            return 'F'
        return None        

    def __parse_full_name(self, speaker_text):
        """Parse the full name of the speaker from the whole speaker line.

        The name is what comes after "Domnul"/"Doamna" (or the mistyped "Domnule")
        and before a note in brackets or the colon: 

        'Domnul Ştefan Cazimir (din sală):' -> 'Ştefan Cazimir'.

        It is taken from the whole line, not from the <font> element alone: on some
        pages the <font> ends inside the note, 'Domnul Ştefan Cazimir (', which
        left a stray '(' in the name (1996-05-21, sections 111 and 306)

        Parameters
        ----------
        speaker_text: str, required
            The whole speaker line, e.g. 'Domnul Ştefan Cazimir (din sală):'.

        Returns
        -------
        full_name: str
            The full name of the speaker.
        """
        
        name = re.sub(r'^\s*(domnule?|doamna)\b', '', speaker_text, flags=re.IGNORECASE) # remove the title at the start (Domnul, Domnule or Doamna)
        name = re.split(r'[(:]', name, maxsplit=1)[0] # the name ends at the first "(" or ":"
        return name.strip()

    def __parse_profile_url(self, element):
        """Parse the profile URL of the speaker if present.

        Parameters
        ----------
        element: etree.Element, required
             The element containing speaker information.

        Returns
        -------
        profile_url: str
            The full URL of the speaker profile if present; otherwise None.
        """
        profile_url = None
        anchors = [
            a for a in element.iterdescendants(tag='a')
            if a.get('target') == "PARLAMENTARI"
        ]

        if len(anchors) > 0:
            profile_url = anchors[0].get('href')
            profile_url = self.__ulr_builder.build_full_URL(profile_url)

        return profile_url

    def __parse_annotation(self, speaker_text):
        """Parse the annotation from the whole speaker line, if present.

        The annotation is the text between the first '(' and ')', without the brackets:
        'Domnul Vida Iuliu (din sală):' -> 'din sală'

        It is taken from the whole speaker line, not from the <i> element as initially done.
        On some pages the <i> holds only part of it (' (' on 1996-05-21, section 306) or the
        line has no <i> at all (section 254).

        Parameters
        ----------
        speaker_text: str, required
            The whole speaker line, e.g. 'Domnul Vida Iuliu (din sală):'

        Returns
        -------
        annotation: str
            The annotation beside the speaker name if present; otherwise None.
        """

        m = re.search(r"\(([^)]*)\)", speaker_text) # the text between the first '(' and ')'
        return m.group(1).strip() if m else None
    

class SpeakerProfileCrawler:
    """Crawl speaker profile page."""

    def __init__(self):
        """Create a new instance of the class."""
        self.__browser = Browser()

    def crawl(self, profile_url):
        """Crawl speaker profile data from provided URL.

        Parameters
        ----------
        profile_url: str, required
            The profile URL of the speaker.

        Returns
        -------
        profile_info: dict
            The information parsed from the profile page.
        """
        html_root = self.__browser.load_page(profile_url)
        first_name, last_name = self.__parse_name(html_root)
        profile_info = {
            'first_name': first_name,
            'last_name': last_name,
            'mp_type': self.__parse_mp_type(html_root),
            'affiliation': None,
            'profile_picture': None
        }
        return profile_info

    def __parse_name(self, html_root):
        """Parse the first and last names from the provided element.

        Parameters
        ----------
        html_root: etree.Element, required
            The HTML root of the profile page.

        Returns
        -------
        (first_name, last_name): tuple of (list of str, list of str)
            The first and last names of the speaker split into constituent parts by space.
        """
        name_elements = list(html_root.cssselect('div.boxTitle h1'))
        if len(name_elements) == 0:
            return (None, None)
        name = name_elements[0].text_content()
        first_name, last_name = [], []
        for part in name.split():
            if part.isupper():
                last_name.append(part)
            else:
                first_name.append(part)
        return first_name, last_name

    def __parse_mp_type(self, html_root):
        """Parse the type of member of parliament from profile page.

        Parameters
        ----------
        html_root: etree.Element, required
            The HTML root of the profile page.

        Returns
        -------
        mp_type: str
            The type of member of parliament; can be either 'Senator' or 'Deputy'.
        """
        profile_sections = list(html_root.cssselect('div.boxDep h3'))
        member_type = profile_sections[0]
        member_type_text = member_type.text_content()
        if 'deputat' in member_type_text.lower():
            return 'Deputy'
        else:
            return 'Senator'
