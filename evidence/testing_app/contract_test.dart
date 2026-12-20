import 'package:test/test.dart';
import 'package:testing_app/models/favorites.dart';

void main() {
  test('duplicate add leaves a unique ordered list and sends no event', () {
    final favorites = Favorites();
    addTearDown(favorites.dispose);
    var events = 0;
    favorites.addListener(() => events++);
    favorites.add(7);
    favorites.add(3);
    favorites.add(7);
    expect(favorites.items, [7, 3]);
    expect(events, 2);
  });

  test('missing removal is silent and re-adding appends exactly once', () {
    final favorites = Favorites();
    addTearDown(favorites.dispose);
    final changes = <List<int>>[];
    favorites.addListener(() => changes.add([...favorites.items]));
    favorites.remove(99);
    favorites.add(7);
    favorites.add(3);
    favorites.remove(7);
    favorites.remove(7);
    favorites.add(7);
    expect(changes, [
      [7],
      [7, 3],
      [3],
      [3, 7],
    ]);
  });
}
