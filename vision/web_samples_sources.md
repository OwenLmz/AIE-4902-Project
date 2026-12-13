# Web Sample Image Sources

These images are public web samples used only for sanity-checking the YOLO + ROI + state-machine pipeline. They are not a formal accuracy benchmark for the target school library.

## Selected test images

| Local file | Source page | Direct image URL | Test purpose |
|---|---|---|---|
| `images/web_test/WEB-S3_free_empty_room.jpg` | University of Delaware Library, Museums and Press - Study Spaces | `https://library.udel.edu/ourspaces/wp-content/uploads/sites/32/2018/10/20090508_0192-405x270.jpg` | Check for a `free` seat in an empty room |
| `images/web_test/WEB-S4_suspected_backpack.jpg` | University of Delaware Library, Museums and Press - Study Spaces | `https://library.udel.edu/ourspaces/wp-content/uploads/sites/32/2018/10/IMG_1901-405x270.jpg` | Backpack with no person in the ROI. The first observation starts the timer. The seat becomes `suspected` only after the configured interval. |
| `images/web_test/WEB-S5_occupied_student.jpg` | University of Delaware Library, Museums and Press - Study Spaces | `https://library.udel.edu/ourspaces/wp-content/uploads/sites/32/2018/10/IMG_6552-405x270.jpg` | Check for a person in the ROI and an `occupied` seat |

## Other downloaded candidates

| Local file | Source page | Direct image URL |
|---|---|---|
| `images/web_samples/WEB-02_occupied_students.jpg` | University of Delaware Library, Museums and Press - Strategic Directions Overview | `https://library.udel.edu/strategicdirections/wp-content/uploads/sites/18/2017/09/05-Overview-1.jpg` |
| `images/web_samples/WEB-04_research_scholarship.jpg` | University of Delaware Library, Museums and Press - Research, Scholarship and Discovery | `https://library.udel.edu/strategicdirections/wp-content/uploads/sites/18/2017/09/02-ResearchScholarship.jpg` |
