import sys, os
sys.path.insert(0, os.getcwd())
import tokenizers
print('version:', tokenizers.__version__)
from tokenizers import Tokenizer, models, pre_tokenizers, normalizers
t = Tokenizer(models.BPE())
t.pre_tokenizer = pre_tokenizers.Whitespace()
e = t.encode('Hello z/OS')
assert e is not None
n = normalizers.Sequence([normalizers.NFD(), normalizers.Lowercase()])
assert type(n).__name__ == 'Sequence'
available = [x for x in dir(pre_tokenizers) if not x.startswith('_')]
assert 'ByteLevel' in available
assert 'BertPreTokenizer' in available
assert 'Metaspace' in available
from tokenizers import decoders
d = decoders.ByteLevel()
assert type(d).__name__ == 'ByteLevel'
print('SMOKE_TOTAL=1 ok: tokenizers on z/OS')
