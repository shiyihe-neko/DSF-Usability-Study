# Supplementary Materials

This repository contains the supplementary materials for our work on
**Reading Between the Braces:On Textual Data Serialization Format Usability**.  
It includes our crowd-work user study data, and multiple analysis notebooks. We detail what is included in the repo as below

1. We include the raw data from revisit as zip files. 

   - `tabular.zip`
   - `config.zip`
   - `config_before.zip`

   `tabular.zip`: data collected from participants who completed tasks in the tabular data context.
   `config.zip`: data collected from participants who completed tasks in the configuration data context.
   The final analysis results reported in the paper are based on these two datasets.

   `config_before.zip`: the initial version of the configuration dataset. In our first run, we observed anomalous results between JSON and JSONC. Upon closer inspection, we resampled the JSONC data for the config group. The corrected dataset is what we refer to as `config.zip` above. This folder contains the configuration data prior to resampling.

Our main analysis notebooks require that the above zip be extracted.

2. We include notebooks for analyzing this data at

   - `data_process.ipynb`
   - `grammar_size.ipynb` (this notebook demonstrates how we computed the grammar size of different formats in Tree-sitter)

   Next you can explore `dsf-vis` to view the code we used for generating visualizations,  
   and check `stat.ipynb` for the code we used in statistical analyses.

2. The notebook `get_hacker_news.ipynb` shows how we used the Hacker News API to query relevant posts and their comments.

3. The notebook `auto_grader.ipynb` documents our attempt to automatically compute the similarity between user answers and ground-truth answers using tree edit distance, and to combine this with parse rate for a total score.

4. The notebook `jsonc_check.ipynb` records how we compared the distributional anomalies of the JSONC config group before and after resampling.  
   To use this notebook, you need to run `auto_grader.ipynb` first, since the anomalies were identified based on the automatic grading method.

## Crowd Work User Study

An example of the study can be found [here](https://dsf-study.netlify.app/a-usability-study-config/).