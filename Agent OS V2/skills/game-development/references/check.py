"""قواعد المشهد أولًا، ثم إعادة لعب من حزمة جديدة في طرفية مستقلة."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import zipapp

from scene.game import Round


SCENE = Path(__file__).resolve().parent / 'scene'


def require(ok, message):
    if not ok:
        raise SystemExit('FAIL: ' + message)


def main():
    start = Round()
    require(start.board() == '@.~.B', 'initial board')
    lost = start.move('j')
    require(lost.outcome == 'lost' and lost.move('w') == lost, 'water and terminal loss')
    near = start.move('w').move('j')
    require(near.board() == '..~@B' and near.jumps == 0 and near.move('j') == near, 'spent jump')
    won = near.move('w')
    require(won.outcome == 'won' and won.move('w') == won, 'beacon and terminal win')
    print('PASS: قواعد الخسارة والفوز ونفاد القفزة وتوقف الجولة')

    inputs = 'j\nw\nr\nw\nj\nj\nw\nw\nr\nq\n'
    expected = [
        ('@.~.B', 'الجولة مستمرة', 1), ('..@.B', 'سقطت في الماء', 0),
        ('..@.B', 'سقطت في الماء', 0), ('@.~.B', 'الجولة مستمرة', 1),
        ('.@~.B', 'الجولة مستمرة', 1), ('..~@B', 'الجولة مستمرة', 0),
        ('..~@B', 'الجولة مستمرة', 0), ('..~.@', 'وصلت إلى الفنار', 0),
        ('..~.@', 'وصلت إلى الفنار', 0), ('@.~.B', 'الجولة مستمرة', 1),
    ]
    with TemporaryDirectory() as temp:
        package = Path(temp) / 'crossing.pyz'
        zipapp.create_archive(SCENE, target=package,
                              filter=lambda path: path.as_posix() in ('__main__.py', 'game.py'))
        for entry in (SCENE, package):
            proc = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(entry)], cwd=temp,
                                  input=inputs, capture_output=True, text=True, encoding='utf-8', timeout=5)
            require(proc.returncode == 0, proc.stderr)
            lines = proc.stdout.splitlines()
            frames = [(line, lines[i + 1]) for i, line in enumerate(lines[:-1]) if '@' in line and ' ' not in line]
            require(frames == [(board, f'{text} | قفزات متبقية: {jumps}') for board, text, jumps in expected],
                    f'{entry.name}: تسلسل المشاهد {frames!r}')
            print(f'PASS: {entry.name}: خسارة، إعادة بدء، فوز، إعادة بدء وخروج')


if __name__ == '__main__':
    main()
