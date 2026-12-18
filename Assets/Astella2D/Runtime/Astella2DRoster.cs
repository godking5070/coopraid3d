using System;
using System.Collections.Generic;
using UnityEngine;

namespace Astella.TwoD
{
    public sealed class PixelCharacter
    {
        public string Id;
        public string Name;
        public PixelRole Role;
    }

    /// <summary>
    /// Sephiria-style isometric 4-diagonal pixel sprite loader for characters (44x44 equipped,
    /// 4 frames x 4 directions at PPU 16) and bosses (96x96 native, 4 frames x 4 directions at PPU 16).
    /// Direction rows: 0 front_right (SE), 1 front_left (SW), 2 back_left (NW), 3 back_right (NE).
    /// </summary>
    public static class Astella2DRoster
    {
        public const float PixelPerUnit = 16f;
        private const int CharCellSize = 44;
        private const float CharFootPivotY = 9f / CharCellSize;
        private const int BossCellSize = 96;
        private const float BossFootPivotY = 10f / BossCellSize;
        private const int BossHardCellSize = 128;
        private const float BossHardFootPivotY = 10f / BossHardCellSize;
        private const int FramesPerRow = 4;
        private const int DirectionRows = 4;
        private const float CharIdleFps = 6f;
        private const float CharWalkFps = 8f;
        private const float BossIdleFps = 5f;
        private const float BossWalkFps = 6f;

        private static readonly string[] DirectionNames =
        {
            "front_right", "front_left", "back_left", "back_right"
        };

        private static readonly Dictionary<string, Sprite[,]> CachedSheets =
            new Dictionary<string, Sprite[,]>();

        public static readonly IReadOnlyList<PixelCharacter> All = Array.AsReadOnly(new[]
        {
            new PixelCharacter { Id = "guardian", Name = "수호기사", Role = PixelRole.Tank },
            new PixelCharacter { Id = "lance-knight", Name = "랜스 창기사", Role = PixelRole.Tank },
            new PixelCharacter { Id = "hammer-knight", Name = "성전 망치 기사", Role = PixelRole.Tank },
            new PixelCharacter { Id = "chronomancer", Name = "시간술사", Role = PixelRole.Healer },
            new PixelCharacter { Id = "bard", Name = "음유시인", Role = PixelRole.Healer },
            new PixelCharacter { Id = "alchemist", Name = "연금술사", Role = PixelRole.Healer },
            new PixelCharacter { Id = "dual-blade", Name = "쌍검 암살자", Role = PixelRole.Melee },
            new PixelCharacter { Id = "dragon-lancer", Name = "용창사", Role = PixelRole.Melee },
            new PixelCharacter { Id = "forest-archer", Name = "숲의 궁수", Role = PixelRole.Ranged },
            new PixelCharacter { Id = "machinist", Name = "기공사", Role = PixelRole.Ranged },
            new PixelCharacter { Id = "nebula-mage", Name = "성운술사", Role = PixelRole.Caster },
            new PixelCharacter { Id = "causality-mage", Name = "인과술사", Role = PixelRole.Caster },
            new PixelCharacter { Id = "iris", Name = "이리스", Role = PixelRole.Caster }
        });

        /// <summary>Returns the idle frame 0 for UI portraits or static directional queries.</summary>
        public static Sprite Frame(int characterIndex, Vector2 direction) =>
            Frame(characterIndex, direction, false, 0f);

        /// <summary>Returns the animated Sephiria 4-diagonal idle or walk frame for a playable character.</summary>
        public static Sprite Frame(int characterIndex, Vector2 direction, bool moving, float animTime)
        {
            if (characterIndex < 0 || characterIndex >= All.Count)
            {
                throw new ArgumentOutOfRangeException(nameof(characterIndex), characterIndex,
                    "Character index must refer to an entry in Astella2DRoster.All.");
            }

            ValidateDirection(direction);
            int dirRow = DirectionRow(direction);
            float fps = moving ? CharWalkFps : CharIdleFps;
            int frameCol = Mathf.FloorToInt(Mathf.Max(0f, animTime) * fps) % FramesPerRow;
            string id = All[characterIndex].Id;
            string mode = moving ? "walk" : "idle";
            string key = "char:" + id + ":" + mode;
            string resourcePath = "Astella2D/Sephiria/Characters/" + id + "_" + mode;
            return GetOrBuild(key, resourcePath, CharCellSize, new Vector2(0.5f, CharFootPivotY))[dirRow, frameCol];
        }

        /// <summary>
        /// Returns the animated Sephiria 4-diagonal idle or walk frame for an encounter boss.
        /// When awakened is true, loads the Phase 2 128x128 Hard form sprite sheet.
        /// </summary>
        public static Sprite BossFrame(string bossId, Vector2 direction, bool moving, float animTime, bool awakened = false)
        {
            if (string.IsNullOrEmpty(bossId))
            {
                throw new ArgumentException("Boss id is required.", nameof(bossId));
            }

            ValidateDirection(direction);
            int dirRow = DirectionRow(direction);
            float fps = moving ? BossWalkFps : BossIdleFps;
            int frameCol = Mathf.FloorToInt(Mathf.Max(0f, animTime) * fps) % FramesPerRow;
            string mode = moving ? "walk" : "idle";
            string suffix = awakened ? "_hard_" + mode : "_" + mode;
            int cellSize = awakened ? BossHardCellSize : BossCellSize;
            float pivotY = awakened ? BossHardFootPivotY : BossFootPivotY;
            string key = "boss:" + bossId + ":" + (awakened ? "hard:" : "normal:") + mode;
            string resourcePath = "Astella2D/Sephiria/Bosses/" + bossId + suffix;
            return GetOrBuild(key, resourcePath, cellSize, new Vector2(0.5f, pivotY))[dirRow, frameCol];
        }

        /// <summary>
        /// Maps a 2D facing vector to the four Sephiria isometric diagonal rows:
        /// 0 front_right (x>=0, y<=0), 1 front_left (x<0, y<=0), 2 back_left (x<0, y>0), 3 back_right (x>=0, y>0).
        /// </summary>
        public static int DirectionRow(Vector2 direction)
        {
            bool back = direction.y > 0.05f;
            bool left = direction.x < -0.05f;
            if (!back && !left) return 0; // front_right
            if (!back && left) return 1;  // front_left
            if (back && left) return 2;   // back_left
            return 3;                     // back_right
        }

        private static Sprite[,] GetOrBuild(string key, string resourcePath, int cellSize, Vector2 pivot)
        {
            if (CachedSheets.TryGetValue(key, out Sprite[,] cached) && cached[0, 0] != null)
            {
                return cached;
            }

            if (cached != null)
            {
                DestroySheet(cached);
            }

            Texture2D texture = Resources.Load<Texture2D>(resourcePath);
            if (texture == null)
            {
                throw new InvalidOperationException("Missing Sephiria 2D sprite sheet: " + resourcePath);
            }

            int expected = cellSize * FramesPerRow;
            if (texture.width != expected || texture.height != expected)
            {
                throw new InvalidOperationException(
                    "Expected " + expected + "x" + expected + " sheet for " + resourcePath +
                    ", got " + texture.width + "x" + texture.height + ".");
            }

            var grid = new Sprite[DirectionRows, FramesPerRow];
            for (int row = 0; row < DirectionRows; row++)
            {
                int rectY = (DirectionRows - 1 - row) * cellSize;
                for (int col = 0; col < FramesPerRow; col++)
                {
                    int rectX = col * cellSize;
                    var sprite = Sprite.Create(texture, new Rect(rectX, rectY, cellSize, cellSize),
                        pivot, PixelPerUnit, 0, SpriteMeshType.FullRect);
                    sprite.name = key + "_" + DirectionNames[row] + "_f" + col;
                    grid[row, col] = sprite;
                }
            }

            CachedSheets[key] = grid;
            return grid;
        }

        private static void ValidateDirection(Vector2 direction)
        {
            if (float.IsNaN(direction.x) || float.IsInfinity(direction.x) ||
                float.IsNaN(direction.y) || float.IsInfinity(direction.y))
            {
                throw new ArgumentException("Facing direction must contain finite numbers.", nameof(direction));
            }
        }

        public static void Release()
        {
            foreach (Sprite[,] sheet in CachedSheets.Values)
            {
                DestroySheet(sheet);
            }

            CachedSheets.Clear();
        }

        private static void DestroySheet(Sprite[,] sheet)
        {
            for (int r = 0; r < sheet.GetLength(0); r++)
            {
                for (int c = 0; c < sheet.GetLength(1); c++)
                {
                    Sprite sprite = sheet[r, c];
                    if (sprite == null) continue;
                    if (Application.isPlaying) UnityEngine.Object.Destroy(sprite);
                    else UnityEngine.Object.DestroyImmediate(sprite);
                }
            }
        }
    }
}
