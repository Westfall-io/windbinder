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
from env import GITHOST, GITUSER, GITPASS, VOLUME

import os

import git

"""Utilities for cloning and initializing git repositories for artifacts.

This module provides helper functions used by Windbinder to parse
repository paths, clone remote repositories into a local `artifact`
directory, and initialize a git repository under the configured
`VOLUME` path.
"""

def parse_repopath(repopath, ref):
    """Parse a repository path string into components.

    Args:
        repopath (str): A repository path of the form "org/repo".
        ref (str): The git ref (branch or tag) associated with the repo.

    Returns:
        dict: A dict containing keys ``'org'``, ``'repo'``, and ``'ref'``.
    """

    rp = repopath.split('/')
    path = {
        'repo': rp[1],
        'org': rp[0],
        'ref': ref
    }
    return path

def clone(action):
    """Clone an artifact repository into a local `artifact` directory.

    The function expects an `action` mapping containing an
    ``artifact`` entry with ``full_name`` and ``ref`` keys.

    Args:
        action (dict): Action metadata including artifact information.

    Returns:
        git.Repo: The cloned repository instance.
    """

    print('Downloading git repo for input artifacts.')
    path = parse_repopath(action['artifact']['full_name'], action['artifact']['ref'])
    #print(path)
    ipath = os.path.join(f"https://{GITUSER}:{GITPASS}@"+GITHOST,path['org'], path['repo'])

    # Download the git repo for the artifact
    print('Downloading the repo.')
    repo = git.Repo.clone_from(ipath, 'artifact')
    print('-'*40)
    print('Listing the branches')
    remote_refs = repo.remote().refs
    for refs in remote_refs:
        print('   {}'.format(refs.name))
    print('-'*40)
    print('Checking out branch: {}'.format(path['ref']))
    repo.git.checkout(path['ref'])
    return repo

def init():
    """Initialize a git repository at the configured `VOLUME`.

    The function runs ``git init``, stages all files, and creates
    an initial commit with a default message.

    Returns:
        git.Repo: The initialized repository object.
    """

    print('Initializing git repo.')
    # Git init the directory
    repo2 = git.Repo.init(VOLUME)
    repo2.git.add(all=True)
    # Commit everything here
    repo2.index.commit(":robot: Setting base files.")
    return repo2
