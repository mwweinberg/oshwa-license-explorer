cern-user-explorer.py is the primary script in this repo. It is designed to help explore which licenses are paired with the CERN 2.0 licenses in the OSHWA certification directory.  The output directory is a legacy of old code and isn't currently used.  

Its main outputs are in the command line.  It currently:

- Produces sentences that match up with the 'CERN usage details' blog draft. That should make it easy to update things in the future.

- Prints a series of dictionaries that show which licenses pair with the various CERN licenses.

TODO:

- At this scale it is probably easier to just manually do a license compatibility check/count. Do that.

- Once you have done that, maybe it makes sense to output some markdown charts that can be outputted and pasted into a blog post? 