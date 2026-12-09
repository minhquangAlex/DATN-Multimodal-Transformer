"""Small checks for the final missing-modality evaluation protocol."""
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd
import torch

from src.pipeline.evaluate_stage5 import MissingArticleDataset
from src.pipeline.summarize_stage5_final import _paired_difference
from src.pipeline.train_stage5 import run_stage5


class _Samples:
    def __len__(self):
        return 2

    def __getitem__(self, index):
        return {'article_id': ('A', 'B')[index],
                'history': torch.arange(12, dtype=torch.float32).unsqueeze(-1),
                'image_available': True, 'text_available': True}


class Stage5FinalProtocolTests(unittest.TestCase):
    def test_invalid_experiment_list_fails_before_any_training(self):
        for names in (('full_training', 'unknown'), ('full_training', 'full_training'), ()):
            with self.subTest(names=names), patch('src.pipeline.train_stage5.run_stage4') as train:
                with self.assertRaises(ValueError):
                    run_stage5(processed_data_dir='unused', embeddings_dir='unused', experiments=names)
                train.assert_not_called()

    def test_fixed_article_mask_and_partial_history(self):
        for weeks in (3, 6, 9):
            label = 'partial_history' if weeks == 6 else f'partial_history_{weeks}'
            data = MissingArticleDataset(_Samples(), {'A'}, label)
            self.assertEqual(data[0]['history_mask'].flatten().tolist(),
                             [False]*(12-weeks) + [True]*weeks)
            self.assertTrue(data[1]['history_mask'].all())
        images = MissingArticleDataset(_Samples(), {'A'}, 'missing_image')
        self.assertFalse(images[0]['image_available'])
        self.assertTrue(images[1]['image_available'])

    def test_paired_bootstrap_uses_identical_targets_and_keys(self):
        left = pd.DataFrame({'article_id': ['A', 'B'], 'forecast_origin': ['2020-W01']*2,
                             'horizon': [1]*2, 'actual': [1., 3.],
                             'absolute_error': [0., 2.]})
        right = left.copy()
        right['absolute_error'] = [1., 1.]
        result = _paired_difference(left, right, 2026, 200)
        self.assertEqual(result['n_articles'], 2)
        self.assertAlmostEqual(result['MAE_difference'], 0.)
        wrong = right.copy()
        wrong.loc[0, 'actual'] = 10.
        with self.assertRaises(ValueError):
            _paired_difference(left, wrong, 2026, 200)


if __name__ == '__main__':
    unittest.main()
