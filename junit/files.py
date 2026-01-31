# Copyright (c) 2023-2024 Westfall Inc.
#
# This file is part of Windbinder.
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published by
# the Free Software Foundation, and can be found in the file NOTICE inside this
# git repository.
#
# This program is distributed in the hope that it will be useful
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.
from env import *

import os, shutil

from junitparser import JUnitXml, Error, Failure

"""Utilities for discovering and copying JUnit XML test reports.

This module provides helpers to detect whether a file is a JUnit
report, inspect test suites for errors, and copy identified reports
to a temporary location for further processing.
"""

class JUnitErrorException(Exception):
    pass

def check_is_junit(file):
    """Check whether a file is a JUnit XML report and parse it.

    Args:
        file (str): Path relative to `VOLUME` to the candidate file.

    Returns:
        tuple: ``(is_junit, xml)`` where ``is_junit`` is a bool and
        ``xml`` is a parsed ``JUnitXml`` instance or an empty string.
    """

    _, ext = os.path.splitext(file)
    if '.xml' == ext:
        # This might be a junit test
        print('Checking if this file ({}) is a junit report.'.format(file))

        try:
            # Try to read it as junit
            xml = JUnitXml.fromfile(os.path.join(VOLUME, file))
        except Exception as e:
            # This couldn't be parsed.
            print("File {} wasn't a readable junit report.".format(file))
            xml = ''
        return xml != '', xml
    else:
        # This didn't have the correct file type for junit
        print('File type: {} found in file {}.'.format(ext, file))
        return False, ''


def handle_junit_case(case):
    """Raise an exception if a JUnit test case contains an error/failure.

    Args:
        case: A junitparser case object.
    """

    r = case.result
    if len(r) == 0:
        return

    if r[0].__class__==Error or r[0].__class__==Failure:
        raise JUnitErrorException

def handle_junit_suite(suite):
    """Inspect all cases in a test suite for errors."""

    for case in suite:
        handle_junit_case(case)

def find_junit_errors(xml):
    """Return True if any suite or case in the JUnit xml contains errors.

    Args:
        xml: Parsed ``JUnitXml`` object.

    Returns:
        bool: True if an error/failure was found, False otherwise.
    """

    try:
        for suite in xml:
            handle_junit_suite(suite)

    except JUnitErrorException:
        print('Error Found')
        return True

    print('Successful test found.')
    return False

def find_junit(file):
    """Check a file and return whether it contains JUnit test errors.

    Returns:
        None if the file is not a JUnit XML, otherwise a bool indicating
        whether an error was found.
    """

    check, xml = check_is_junit(file)
    if not check:
        return None

    error = find_junit_errors(xml)
    return error

def copy_file(file):
    """Copy a file from `VOLUME` to the temporary digitalforge directory.

    Errors are logged and swallowed so the caller can continue processing
    other files.
    """

    try:
        shutil.copyfile(
            os.path.join(VOLUME, file),
            os.path.join('/tmp/digitalforge', file)
        )
        return None
    except Exception as e:
        print('Error when copying file. '+str(e))
        # If we run into a file that we can't copy, just forget it ever existed.
        return None

def check_files(files):
    """Process a list of files, detect JUnit errors and copy files.

    The first encountered JUnit file result is returned (None indicates
    no JUnit files were found).
    """

    error = None
    for file in files:
        if error is None:
            # No junit has been found yet
            error = find_junit(file)
        else:
            # A junit has been found
            if not error: # Haven't already found an error
                # check if this file has an error
                error2 = find_junit(file)
            else:
                # Don't open the file, it's already in error state
                error2 = None

            if error2 is not None:
                # Only update error if the result is a junit file.
                error = error2

        copy_file(file)

    return error
