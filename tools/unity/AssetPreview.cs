// Renders assets as the game draws them, for Blender_Assets_Project/tools/unity_preview.py. That script copies this
// file into a throwaway clone of the Unity project; it is never part of the game.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Airships.Core;
using Airships.Game;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Airships.EditorTools
{
    public static class AssetPreview
    {
        const int Width = 380, Height = 440, CrewWidth = 1400, CrewHeight = 620;

        [Serializable] public class Request
        {
            public string staging, output;
            public Item[] items;
            public string[] crew;
            public Pose[] poses;
        }
        [Serializable] public class Item { public string asset, look, faction; public bool before; }
        [Serializable] public class Pose { public string clip; public float time; }

        class View { public string Clip; public float Time, Yaw, Pitch; public bool Close, Dim; }

        static Camera camera;
        static Light sun;

        public static void Run()
        {
            var request = JsonUtility.FromJson<Request>(File.ReadAllText(Environment.GetEnvironmentVariable("PREVIEW_REQUEST")));
            ShaderUtil.allowAsyncCompilation = false;
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
            sun = new GameObject("Sun").AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.color = Palette.SunLight;
            sun.shadows = LightShadows.Soft;
            sun.shadowStrength = 0.75f;
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Trilight;
            camera = new GameObject("Camera").AddComponent<Camera>();
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color(0.55f, 0.65f, 0.75f);
            camera.fieldOfView = 30f;
            camera.nearClipPlane = 0.05f;

            var content = Content();
            var before = request.items.Where(i => i.before).ToDictionary(i => i.asset, i => Row(content, i, request, false));

            if (!string.IsNullOrEmpty(request.staging))
            {
                foreach (var file in Directory.GetFiles(request.staging, "*", SearchOption.AllDirectories))
                {
                    var target = Path.Combine("Assets/Game", Path.GetRelativePath(request.staging, file));
                    Directory.CreateDirectory(Path.GetDirectoryName(target));
                    File.Copy(file, target, true);
                }
                AssetDatabase.Refresh();
                ArtKitImport.ImportAll();
                content = Content();
            }

            foreach (var item in request.items)
            {
                var rows = new List<Texture2D[]>();
                if (before.TryGetValue(item.asset, out var old)) rows.Add(old);
                rows.Add(Row(content, item, request, false));
                rows.Add(Row(content, item, request, true));
                var sheet = new Texture2D(Width * rows[0].Length, Height * rows.Count, TextureFormat.RGB24, false);
                for (var r = 0; r < rows.Count; r++)
                    for (var c = 0; c < rows[r].Length; c++)
                        sheet.SetPixels32(c * Width, (rows.Count - 1 - r) * Height, Width, Height, rows[r][c].GetPixels32());
                File.WriteAllBytes($"{request.output}/{item.asset}.png", sheet.EncodeToPNG());
            }
            if (request.crew.Length > 0) File.WriteAllBytes($"{request.output}/lineup.png", Lineup(content, request.crew).EncodeToPNG());
            Debug.Log("[preview] done");
        }

        static GameContent Content()
        {
            Resources.UnloadUnusedAssets();
            var content = JsonUtility.FromJson<GameContent>(File.ReadAllText("Assets/Game/Resources/game_content.json"));
            content.campaign = ContentLoader.Campaign();
            return content;
        }

        static Texture2D[] Row(GameContent content, Item item, Request request, bool low)
        {
            KitArt.ForceLow = low;
            var character = !string.IsNullOrEmpty(item.look);
            var views = character ? CharacterViews(request) : StaticViews();
            // The first picture of a freshly loaded model can come out black or unposed, so take it twice.
            Shoot(content, item, views[0]);
            return views.Select(v => Shoot(content, item, v)).ToArray();
        }

        static View[] CharacterViews(Request request)
        {
            var views = new List<View> { new View { Clip = "Idle", Yaw = 12f, Pitch = 8f }, new View { Clip = "Idle", Yaw = 200f, Pitch = 8f } };
            views.AddRange(request.poses.Select(p => new View { Clip = p.clip, Time = p.time, Yaw = 12f, Pitch = 8f }));
            views.Add(new View { Clip = "Walk", Time = 0.5f, Yaw = -30f, Pitch = 8f });
            views.Add(new View { Clip = "Talk", Time = 0.4f, Yaw = 25f, Pitch = 5f, Close = true });
            views.Add(new View { Clip = "Talk", Time = 0.4f, Yaw = -25f, Pitch = 5f, Close = true, Dim = true });
            return views.ToArray();
        }

        static View[] StaticViews() => new[]
        {
            new View { Yaw = 0f, Pitch = 8f }, new View { Yaw = 40f, Pitch = 20f }, new View { Yaw = 90f, Pitch = 8f },
            new View { Yaw = 180f, Pitch = 8f }, new View { Yaw = 0f, Pitch = 80f }, new View { Yaw = 40f, Pitch = 20f, Dim = true },
        };

        static Texture2D Shoot(GameContent content, Item item, View view)
        {
            // Every picture gets its own copy, hidden afterwards: a skinned mesh keeps its first pose within a frame.
            // They all stand at the origin, because shadows turn speckled far from it.
            GameObject root;
            Bounds frame;
            if (view.Clip != null)
            {
                var model = Models.CreateCharacter(item.asset, item.look, null, true, content);
                root = model.Root;
                Sample(model, view.Clip, view.Time);
                var tall = model.HeadHeight;
                frame = view.Close ? new Bounds(Vector3.up * tall * 0.83f, Vector3.one * tall * 0.52f) : new Bounds(Vector3.up * tall * 0.54f, Vector3.one * tall * 1.22f);
            }
            else
            {
                root = KitArt.Spawn(item.asset, null);
                KitArt.Paint(root, KitArt.NewMaterial(item.asset + " Paint", item.faction));
                var renderers = root.GetComponentsInChildren<Renderer>();
                frame = renderers[0].bounds;
                foreach (var r in renderers) frame.Encapsulate(r.bounds);
                frame.size = Vector3.one * frame.size.magnitude * 0.95f;
            }
            var picture = Take(frame, view, Width, Height);
            root.SetActive(false);
            return picture;
        }

        static void Sample(CharacterModel model, string name, float time)
        {
            var clips = model.Animation != null ? model.Animation.Clips : null;
            if (clips == null || clips.Length == 0) return;
            var clip = clips.FirstOrDefault(c => c.name == name || c.name.EndsWith("_" + name) || c.name.EndsWith("|" + name));
            if (clip == null)
            {
                Debug.Log($"[preview] note: {model.Root.name} has no {name} clip, so that picture shows {clips[0].name}");
                clip = clips[0];
            }
            clip.SampleAnimation(model.Root, Mathf.Min(time, clip.length));
        }

        // The game's own daylight (WorldStage.BuildSun and BuildSky), or 30% of it. The sun turns with the camera, so
        // every side of a model is seen lit.
        static void SetLight(View view)
        {
            var light = view.Dim ? 0.3f : 1f;
            sun.transform.rotation = Quaternion.Euler(47f, view.Yaw + 180f - 38f, 0f);
            sun.intensity = 1.15f * light;
            Color sky = Palette.AmbientSky * light, ground = Palette.AmbientGround * light;
            RenderSettings.ambientSkyColor = RenderSettings.ambientEquatorColor = sky;
            RenderSettings.ambientGroundColor = ground;
            Shader.SetGlobalColor("_AirshipsSkyAmbient", sky.linear);
            Shader.SetGlobalColor("_AirshipsGroundAmbient", ground.linear);
            camera.backgroundColor = view.Dim ? new Color(0.16f, 0.18f, 0.26f) : new Color(0.55f, 0.65f, 0.75f);
        }

        static Texture2D Take(Bounds frame, View view, int width, int height)
        {
            var distance = frame.size.y * 0.5f / Mathf.Tan(camera.fieldOfView * 0.5f * Mathf.Deg2Rad);
            if (width < height) distance *= (float)height / width;
            // The kit's models face +Z here, so yaw 0 looks at their front.
            camera.transform.position = frame.center + Quaternion.Euler(-view.Pitch, view.Yaw, 0f) * Vector3.forward * distance;
            camera.transform.LookAt(frame.center);
            camera.farClipPlane = distance * 4f;
            SetLight(view);
            var target = new RenderTexture(width, height, 24) { antiAliasing = 4 };
            var flat = new RenderTexture(width, height, 0);
            camera.targetTexture = target;
            camera.Render();
            Graphics.Blit(target, flat);
            RenderTexture.active = flat;
            var picture = new Texture2D(width, height, TextureFormat.RGB24, false);
            picture.ReadPixels(new Rect(0, 0, width, height), 0, 0);
            picture.Apply();
            RenderTexture.active = null;
            camera.targetTexture = null;
            target.Release();
            flat.Release();
            return picture;
        }

        static Texture2D Lineup(GameContent content, string[] looks)
        {
            KitArt.ForceLow = false;
            const float gap = 1.6f;
            for (var i = 0; i < looks.Length; i++)
            {
                var model = Models.CreateCharacter(looks[i], looks[i], null, true, content);
                Sample(model, "Idle", 0f);
                model.Root.transform.position = Vector3.right * gap * ((looks.Length - 1) * 0.5f - i);
            }
            var high = Mathf.Max(2.9f, (looks.Length * gap + 0.8f) * CrewHeight / CrewWidth);
            return Take(new Bounds(Vector3.up * 1.15f, Vector3.one * high), new View { Yaw = 0f, Pitch = 5f }, CrewWidth, CrewHeight);
        }
    }
}
