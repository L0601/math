#!/usr/bin/env python3
"""测试 init_cache 执行时间"""
import time
import sys
sys.path.insert(0, '.')

from api.mathematicians import init_cache

print('开始测试 init_cache() 执行时间...')
print('-' * 50)

start = time.time()
init_cache()
end = time.time()

print('-' * 50)
print(f'init_cache() 总耗时: {end - start:.3f} 秒')

if end - start > 2:
    print('\n✗ init_cache() 执行很慢！如果每次请求都执行会导致严重性能问题')
else:
    print('\n✓ init_cache() 执行速度可接受')
#!/usr/bin/env python3
"""测试 init_cache 执行时间"""
import time
import sys
sys.path.insert(0, '.')

from api.mathematicians import init_cache

print('开始测试 init_cache() 执行时间...')
print('-' * 50)

start = time.time()
init_cache()
end = time.time()

print('-' * 50)
print(f'init_cache() 总耗时: {end - start:.3f} 秒')

if end - start > 2:
    print('\n✗ init_cache() 执行很慢！如果每次请求都执行会导致严重性能问题')
else:
    print('\n✓ init_cache() 执行速度可接受')


